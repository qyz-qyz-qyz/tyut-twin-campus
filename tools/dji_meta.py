"""Read DJI Osmo Action timed metadata without decoding or copying video frames.

Field numbers are cross-checked against the public dvtm_ac20x.proto mapping in
https://github.com/DaniilDem/dji-telemetry-export/blob/main/src/dji.rs
and its cited DJI / ExifTool references. This file implements only the fields
needed for local campus calibration and never runs third-party code.
"""
from __future__ import annotations

import json
import shutil
import struct
import subprocess
from collections import Counter
from pathlib import Path


def _varint(data: bytes, pos: int) -> tuple[int, int]:
    value = shift = 0
    while pos < len(data):
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
        shift += 7
        if shift >= 70:
            break
    raise ValueError("truncated or oversized protobuf varint")


def fields(data: bytes) -> dict[int, list[tuple[int, int | bytes]]]:
    """Return field number -> [(wire type, value), ...] for protobuf wire data."""
    result: dict[int, list[tuple[int, int | bytes]]] = {}
    pos = 0
    while pos < len(data):
        key, pos = _varint(data, pos)
        number, wire = key >> 3, key & 7
        if number == 0:
            raise ValueError("protobuf field number zero")
        if wire == 0:
            value, pos = _varint(data, pos)
        elif wire == 1:
            if pos + 8 > len(data):
                raise ValueError("truncated fixed64")
            value, pos = data[pos:pos + 8], pos + 8
        elif wire == 2:
            size, pos = _varint(data, pos)
            if pos + size > len(data):
                raise ValueError("truncated length-delimited field")
            value, pos = data[pos:pos + size], pos + size
        elif wire == 5:
            if pos + 4 > len(data):
                raise ValueError("truncated fixed32")
            value, pos = data[pos:pos + 4], pos + 4
        else:
            raise ValueError(f"unsupported protobuf wire type {wire}")
        result.setdefault(number, []).append((wire, value))
    return result


def _one(items, number: int, wire: int | None = None):
    for item_wire, value in items.get(number, ()):
        if wire is None or item_wire == wire:
            return value
    return None


def _nested(items, number: int) -> dict[int, list[tuple[int, int | bytes]]]:
    raw = _one(items, number, 2)
    return fields(raw) if isinstance(raw, bytes) else {}


def _text(value) -> str | None:
    if not isinstance(value, bytes):
        return None
    try:
        return value.decode("utf-8").rstrip("\x00")
    except UnicodeDecodeError:
        return None


def _float(value) -> float | None:
    if isinstance(value, bytes) and len(value) == 4:
        return struct.unpack("<f", value)[0]
    return None


def _double(value) -> float | None:
    if isinstance(value, bytes) and len(value) == 8:
        return struct.unpack("<d", value)[0]
    return None


def _signed64(value) -> int | None:
    if not isinstance(value, int):
        return None
    return value - (1 << 64) if value >= (1 << 63) else value


def _packet_bytes(dump: str) -> bytes:
    chunks = []
    for line in dump.splitlines():
        if ":" not in line:
            continue
        left, rest = line.split(":", 1)
        try:
            int(left.strip(), 16)
        except ValueError:
            continue
        hex_text = rest.split("  ", 1)[0].strip()
        hex_text = "".join(hex_text.split())
        if hex_text:
            chunks.append(bytes.fromhex(hex_text))
    return b"".join(chunks)


def _sample(payload: bytes) -> dict:
    product = fields(payload)
    result = {}

    clip = _nested(product, 1)
    header = _nested(clip, 1)
    for key, number in (("proto", 1), ("library_version", 2), ("proto_version", 3),
                        ("serial", 5), ("firmware", 6), ("camera", 10)):
        value = _text(_one(header, number, 2))
        if value:
            result[key] = value

    stream = _nested(product, 2)
    video = _nested(stream, 3)
    if video:
        result["video"] = {
            "width": _one(video, 1, 0), "height": _one(video, 2, 0),
            "fps": _float(_one(video, 3, 5)),
        }

    frame = _nested(product, 3)
    frame_header = _nested(frame, 1)
    if frame_header:
        result["frame"] = _one(frame_header, 1, 0)
        result["timestamp_us"] = _one(frame_header, 2, 0)
    gimbal = _nested(frame, 4)
    device = _nested(gimbal, 1)
    name = _text(_one(device, 4, 2))
    if name:
        result["remote"] = name
        result["remote_rate_hz"] = _float(_one(device, 5, 5))

    gps = _nested(gimbal, 2)
    if gps:
        status = _one(gps, 3, 0)
        result["gps_status"] = status
        coords = _nested(gps, 1)
        lat, lon = _double(_one(coords, 2, 1)), _double(_one(coords, 3, 1))
        unit = _one(coords, 1, 0)
        if status in (0, 2) and lat is not None and lon is not None:
            if unit == 0:
                lat, lon = lat * 180 / 3.141592653589793, lon * 180 / 3.141592653589793
            if -90 <= lat <= 90 and -180 <= lon <= 180 and (lat != 0 or lon != 0):
                result["latitude"], result["longitude"] = lat, lon
                altitude = _signed64(_one(gps, 2, 0))
                if altitude is not None:
                    result["altitude_m"] = altitude / 1000
        gps_time = _nested(gps, 6)
        gps_time_text = _text(_one(gps_time, 1, 2))
        if gps_time_text:
            result["gps_time"] = gps_time_text
    return result


def read_track(path: Path, ffprobe: Path | None = None, route_step_s: float = 1.0) -> dict:
    """Summarize camera/remote/GPS metadata. Retain only 1 Hz valid fixes."""
    executable = str(ffprobe or shutil.which("ffprobe") or "ffprobe")
    command = [executable, "-v", "error", "-select_streams", "d:0",
               "-show_entries", "packet=pts_time,data", "-show_packets", "-show_data",
               "-of", "json", str(path)]
    raw = subprocess.run(command, check=True, capture_output=True)
    packets = json.loads(raw.stdout.decode("utf-8")).get("packets", [])
    statuses = Counter()
    remotes = Counter()
    remote_rates = Counter()
    cameras = Counter()
    proto_versions = Counter()
    route = []
    errors = 0
    first_time = None
    last_time = 0.0
    for packet in packets:
        try:
            parsed = _sample(_packet_bytes(packet.get("data", "")))
        except (ValueError, IndexError, struct.error):
            errors += 1
            continue
        cameras.update([parsed["camera"]] if parsed.get("camera") else [])
        remotes.update([parsed["remote"]] if parsed.get("remote") else [])
        remote_rates.update([parsed["remote_rate_hz"]] if parsed.get("remote_rate_hz") else [])
        proto_versions.update([parsed["proto_version"]] if parsed.get("proto_version") else [])
        if parsed.get("gps_status") is not None:
            statuses[str(parsed["gps_status"])] += 1
        t = float(packet.get("pts_time", 0.0))
        first_time = t if first_time is None else first_time
        last_time = t
        if parsed.get("latitude") is not None and (not route or t - route[-1]["video_time_s"] >= route_step_s):
            route.append({"video_time_s": round(t - (first_time or 0.0), 3),
                          "latitude": round(parsed["latitude"], 8),
                          "longitude": round(parsed["longitude"], 8),
                          "altitude_m": parsed.get("altitude_m")})
    count = len(packets)
    return {
        "track": "DJI timed metadata (dvtm/djmd)",
        "sample_count": count,
        "duration_s": round(max(0, last_time - (first_time or 0.0)), 3),
        "camera": cameras.most_common(1)[0][0] if cameras else None,
        "remote": remotes.most_common(1)[0][0] if remotes else None,
        "remote_rate_hz": remote_rates.most_common(1)[0][0] if remote_rates else None,
        "proto_versions": dict(proto_versions),
        "gps_status_counts": dict(sorted(statuses.items())),
        "gps_fix_count": sum(v for k, v in statuses.items() if k in ("0", "2")),
        "gps_track_sample_count": len(route),
        "gps_track_1hz": route,
        "parse_errors": errors,
        "field_mapping_source": "https://github.com/DaniilDem/dji-telemetry-export/blob/main/src/dji.rs",
        "gps_status_legend": {"0": "valid", "1": "invalid", "2": "RTK"},
    }
