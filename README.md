# 太原理工大学 · 双校区数字孪生

<p align="center">
  <strong>TYUT Twin Campus Digital Twin</strong><br>
  <sub>明向校区 × 迎西校区 · Three.js 交互式校园漫游</sub>
</p>

<p align="center">
  <a href="https://www.qiuzhiruoke.click/"><img src="https://img.shields.io/badge/在线体验-网站入口-1677c8?style=flat-square" alt="在线体验"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-2f8f55?style=flat-square" alt="MIT License"></a>
  <a href="https://threejs.org/"><img src="https://img.shields.io/badge/3D-Three.js-111111?style=flat-square" alt="Three.js"></a>
  <img src="https://img.shields.io/badge/版本-v1.1-7654b8?style=flat-square" alt="v1.1">
</p>

<p align="center">
  <img src="site/web/views/mx-湖畔总览-color.webp" alt="明向校区湖畔总览" width="49%">
  <img src="site/web/views/yx-清泽园总览-color.webp" alt="迎西校区清泽园总览" width="49%">
</p>

<p align="center">
  <a href="#在线体验">在线体验</a> ·
  <a href="#项目亮点">项目亮点</a> ·
  <a href="#本机运行">本机运行</a> ·
  <a href="#参与维护">参与维护</a>
</p>

> 这是一个面向太原理工大学校园探索的 Three.js 数字孪生项目。它把公开资料、实拍选帧、Blender 白模和交互式网页组合在一起，让大家可以在浏览器中查看明向校区与迎西校区，步行探索建筑、道路、图书馆、小白龙和天气时间效果。

## 在线体验

- 线上体验：[www.qiuzhiruoke.click](https://www.qiuzhiruoke.click/)
- 明向校区：打开网站后选择「明向校区」
- 迎西校区：打开网站后选择「迎西校区」
- 项目署名：《仇知若渴》

**版本提示**：GitHub 仓库里的源码为 v1.1。线上体验页与仓库更新不同步，发布 v1.1 前，线上可能还没有「期末复习」入口。线上网站由独立的完整发布包部署，这个仓库用于源码协作、场景维护和版本管理。

## 项目亮点

| 模块 | 内容 |
| --- | --- |
| 双校区场景 | 明向校区与迎西校区的校园建筑、道路、绿化和主要地标 |
| Three.js 漫游 | 拖拽旋转、缩放、平移，支持 WASD、方向键和手机摇杆 |
| 建筑探索 | 搜索地标，查看建筑信息，进入部分建筑和图书馆楼层 |
| 白模与材质 | 一键切换建筑白模和材质模式，并支持同机位对照 |
| 天气与时间 | 晴、多云、雨、雪、雾，以及一天中的时间调整 |
| 小白龙 | 校内小白龙车辆模型、乘车点和模拟路线 |
| 实拍档案 | 明向校区实拍选帧与模型机位对照 |
| 期末复习入口 | v1.1 提供本机资料导入窗口，资料只保存在当前浏览器 |

## 交互操作

| 操作 | 作用 |
| --- | --- |
| 鼠标拖拽 | 旋转视角 |
| 滚轮 | 缩放 |
| 右键拖拽 | 平移 |
| WASD / 方向键 | 漫游移动 |
| Shift | 加速 |
| 空格 | 跳跃或刹车 |
| E | 进入建筑、上下车或互动 |
| B | 漫游时招手 |
| V | 切换小白龙车内与跟随视角 |
| M | 楼层导览或路线视图 |
| P | 拍照 |
| Esc | 返回上一级 |

手机端可以使用页面上的摇杆和触控手势。

## 本机运行

### 环境要求

- Python 3.10 或更新版本
- 支持 WebGL 2 的现代浏览器
- Windows、macOS 或 Linux 均可运行静态网页

### 启动网页

在仓库根目录运行：

```powershell
python -X utf8 tools/serve.py --open
```

首次克隆后，如需获取 Blender 工程、渲染资源等 Git LFS 文件，请先安装 Git LFS，再运行 `git lfs install`。也可以在 Windows 上双击 [打开校园.cmd](打开校园.cmd)。网页只监听本机回环地址，不会自动公开你的电脑。

默认地址是：

- [明向校区](http://127.0.0.1:8765/web/?campus=mx)
- [迎西校区](http://127.0.0.1:8765/web/?campus=yx)

### 仅查看已构建网页

如果只想查看网页，不需要重建 Blender 或生成数据，可以在仓库根目录启动一个静态服务器：

```powershell
python -m http.server 8765 --directory site
```

然后打开 [http://127.0.0.1:8765/web/](http://127.0.0.1:8765/web/)。

## 仓库结构

```text
.
├─ site/
│  ├─ web/              Three.js 网页、交互代码、场景清单和本地依赖
│  ├─ generated/        双校区场景数据、导航网格和环境光数据
│  ├─ assets/           网页使用的通用资源
│  ├─ index.html        EdgeOne 根入口
│  └─ edgeone.json      根路径跳转配置
├─ Blender/              校区、室内和小白龙 Blender 工程
├─ model/                建模、室内和车辆生成脚本
├─ tools/                网页服务、渲染与校验工具
├─ docs/                 漫游说明、验收范围和数据增量记录
├─ 打开校园.cmd          Windows 本机启动器
└─ 扫描新增实拍.cmd      实拍增量扫描入口
```

4K 原始渲染图、发布压缩包、原始拍摄视频和中间输出没有放进 GitHub 源码仓库。它们体积较大，也可能包含尚未完成授权核对的素材。线上部署包仍保留完整渲染资源。

## 建模与数据说明

- 明向校区的道路按东门导览牌、实拍选帧和已有地图资料进行匹配。
- 迎西校区主要依据公开平面图和校园影像重建，部分位置等待后续实地复核。
- 建筑尺度、道路位置、车辆线路、人物和天气属于数字孪生演示中的估算或模拟。
- 该项目用于校园浏览、展示和协作建模，不适合作为施工图、测绘成果或实际交通导航。
- 上传新的实拍前，请确认画面中的人物、车牌、校内信息和素材授权情况。

## 期末复习窗口

v1.1 只提供一个空白的资料导入窗口，不预置题库和课程内容。

- 支持按年级、专业、课程和学期分类
- 支持 PDF、Word、PPT、Excel、图片和文本
- 资料使用浏览器 IndexedDB 保存
- 资料只属于当前设备和当前浏览器，不会上传，也不会自动同步给其他访客
- 清除网站数据、更换浏览器或使用无痕窗口可能导致本机资料不可见，请保留原文件

如果未来要做全校共享资料库，需要另行设计服务器端存储、权限和审核流程。

## 参与维护

欢迎提交新的道路校核、建筑位置、实拍选帧、模型修正和网页功能。

协作者克隆仓库后需安装 [Git LFS](https://git-lfs.com/) 并执行 `git lfs install`，以下载大文件。若只需查看网页，可以先本机运行服务，再按场景需要获取所需模型文件。

1. Fork 本仓库并创建分支
2. 在本机运行网页，确认修改前后效果
3. 运行与改动相关的检查
4. 在 Pull Request 中说明数据来源、修改范围和验证方式
5. 对涉及实拍人物、校内敏感信息或第三方素材的内容，先完成授权和脱敏

推荐的提交信息格式如下：

```text
feat: add a campus landmark
fix: correct road alignment
docs: update field-data notes
refactor: simplify scene loader
```

详细约定见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

- 项目作者原创的代码、Blender 工程、模型和选帧采用 [MIT License](LICENSE)，细节与素材边界见 [ASSETS-LICENSE.md](ASSETS-LICENSE.md)。
- `site/web/vendor/` 中的 Three.js 与 Lucide 保留各自上游许可证，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 致谢

感谢提供实拍数据、道路校核、建筑位置反馈和测试建议的同学。项目会持续根据新的现场资料更新，欢迎通过 Issue 或 Pull Request 共同维护。


