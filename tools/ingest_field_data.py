"""Index new first-person campus recordings without modifying the source files.

Run from any working directory with Python 3.13 and imageio-ffmpeg installed.
Keyframes are sampled at 8%, 24%, 40%, 56%, 72%, and 88% of each clip.
Original videos stay in 实地补拍/明向原片. The private contact sheets and
machine-readable metadata are written to 实地补拍/校准索引.
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import imageio_ffmpeg
from dji_meta import read_track

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "实地补拍" / "明向原片"
OUT = ROOT / "实地补拍" / "校准索引"
FFMPEG = Path(imageio_ffmpeg.get_ffmpeg_exe())
FFPROBE = Path(os.environ.get("FFPROBE", "")) if os.environ.get("FFPROBE") else Path(
    shutil.which("ffprobe") or ROOT.parent / "TYUT-Grand" / ".work" / "bin" / "ffprobe.exe"
)
TIMES = (.08, .24, .40, .56, .72, .88)

def probe(path: Path) -> dict:
    command = [str(FFPROBE), "-v", "error", "-show_format", "-show_streams",
               "-of", "json", str(path)]
    result = json.loads(subprocess.check_output(command, text=True, encoding="utf-8"))
    video = next(s for s in result["streams"] if s.get("codec_type") == "video")
    fmt = result.get("format", {})
    return {
        "file": path.name,
        "path": str(path.relative_to(ROOT)),
        "bytes": path.stat().st_size,
        "duration_s": round(float(fmt.get("duration", 0)), 3),
        "codec": video.get("codec_name"),
        "resolution": [video.get("width"), video.get("height")],
        "frame_rate": video.get("avg_frame_rate"),
        "creation_time": video.get("tags", {}).get("creation_time") or fmt.get("tags", {}).get("creation_time"),
        "camera_model": video.get("tags", {}).get("com.apple.quicktime.model") or fmt.get("tags", {}).get("com.apple.quicktime.model"),
        "samples": [],
    }

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in INPUT.iterdir() if p.is_file() and p.suffix.lower() in {".mp4", ".mov", ".m4v"})
    records = []
    fontpath = Path("C:/Windows/Fonts/msyh.ttc")
    font = ImageFont.truetype(str(fontpath), 21) if fontpath.exists() else ImageFont.load_default()
    tiles = []
    for source in files:
        rec = probe(source)
        telemetry = read_track(source, FFPROBE)
        rec["camera_model"] = telemetry["camera"] or rec["camera_model"]
        rec["dji_telemetry"] = {k: v for k, v in telemetry.items() if k != "gps_track_1hz"}
        telemetry_path = OUT / f"{source.stem}.telemetry.json"
        telemetry_path.write_text(json.dumps({
            "purpose": "Local calibration only. Do not publish or copy into the website package.",
            "source_video": str(source.relative_to(ROOT)),
            **telemetry,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        duration = rec["duration_s"]
        stem = source.stem
        thumbs = OUT / stem
        thumbs.mkdir(exist_ok=True)
        signature_path = thumbs / ".source.json"
        signature = {"bytes": source.stat().st_size, "mtime_ns": source.stat().st_mtime_ns}
        same_source = signature_path.exists() and json.loads(signature_path.read_text(encoding="utf-8")) == signature
        for fraction in TIMES:
            at = duration * fraction
            name = f"{stem}_{int(at//60):02d}m{int(at%60):02d}s.jpg"
            frame = thumbs / name
            if not same_source or not frame.is_file():
                cmd = [str(FFMPEG), "-hide_banner", "-loglevel", "error", "-ss", f"{at:.3f}",
                       "-i", str(source), "-frames:v", "1", "-vf", "scale=880:-2",
                       "-q:v", "4", "-y", str(frame)]
                subprocess.run(cmd, check=True)
            rec["samples"].append({"fraction": fraction, "seconds": round(at, 2),
                                   "timecode": f"{int(at//60):02d}:{int(at%60):02d}",
                                   "preview": str(frame.relative_to(ROOT))})
            im = Image.open(frame).convert("RGB")
            im = ImageOps.fit(im, (480, 270), Image.Resampling.LANCZOS)
            tiles.append((im, source.name, rec["samples"][-1]["timecode"]))
        records.append(rec)
        signature_path.write_text(json.dumps(signature, indent=2), encoding="utf-8")
        print(source.name, f"{duration/60:.1f} min", rec["resolution"],
              rec["camera_model"], f"GPS fixes={telemetry['gps_fix_count']}",
              f"parse errors={telemetry['parse_errors']}", flush=True)
    cellw, cellh, cols = 500, 309, 3
    rows = math.ceil(len(tiles) / cols)
    sheet = Image.new("RGB", (cellw * cols, cellh * rows), "#edf1f4")
    draw = ImageDraw.Draw(sheet)
    for i, (im, name, tc) in enumerate(tiles):
        x, y = (i % cols) * cellw + 10, (i // cols) * cellh + 8
        sheet.paste(im, (x, y))
        caption = f"{name}   ·   {tc}"
        draw.text((x + 2, y + 276), caption, font=font, fill="#18324a")
    sheet.save(OUT / "明向_巡拍抽帧索引.jpg", quality=91, optimize=True)
    total_samples = sum(r["dji_telemetry"]["sample_count"] for r in records)
    gps_fixes = sum(r["dji_telemetry"]["gps_fix_count"] for r in records)
    parse_errors = sum(r["dji_telemetry"]["parse_errors"] for r in records)
    protocols = sorted({v for r in records for v in r["dji_telemetry"]["proto_versions"]})
    cameras = sorted({r["camera_model"] for r in records if r["camera_model"]})
    remotes = sorted({r["dji_telemetry"]["remote"] for r in records if r["dji_telemetry"]["remote"]})
    (OUT / "manifest.json").write_text(json.dumps({
        "purpose": "Private visual calibration. Contact sheet is not a survey or public footage asset.",
        "generated_at": __import__("datetime").datetime.now().astimezone().isoformat(timespec="seconds"),
        "updated_from_directory": str(INPUT.relative_to(ROOT)),
        "source_files": records,
        "limits": [f"Indexed metadata protocols: {', '.join(protocols) or 'unavailable'}. Cameras: {', '.join(cameras) or 'unavailable'}. GPS remotes: {', '.join(remotes) or 'none detected'}.",
                   f"Across {total_samples:,} timed metadata samples there are {gps_fixes:,} valid GPS fixes and {parse_errors:,} parser errors.",
                   "The camera/remote metadata is not a survey. Campus coordinates and heights remain approximate until checked against identifiable points or survey data."],
        "field_mapping_source": "https://github.com/DaniilDem/dji-telemetry-export/blob/main/src/dji.rs",
        "private_telemetry_sidecars": "One JSON file per source clip. These local calibration files are excluded from website exports.",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Indexed", len(files), "source videos and", len(tiles), "frames", flush=True)

if __name__ == "__main__":
    main()
