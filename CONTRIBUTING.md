# 参与贡献

感谢你愿意一起维护太原理工大学双校区数字孪生。

## 开始之前

请先阅读 README 中的建模与数据说明。项目中的部分建筑位置、道路和材质仍是估算结果，提交时请明确区分实测信息、公开资料和个人推断。

## 提交内容

适合提交的内容包括：

- 建筑、道路、地标位置修正
- 新的校园实拍选帧
- Blender 白模与材质改进
- Three.js 交互、性能和移动端适配
- 漫游说明、数据来源和校验工具改进

请不要直接提交：

- 未经授权的照片、视频、字体或模型
- 可识别的个人信息、车牌和非公开校内信息
- 原始拍摄视频、临时缓存和本机绝对路径
- 生成的发布压缩包或重复的 4K 原图

## Pull Request 建议

请在描述中写清：

- 修改了什么
- 使用了哪些数据来源
- 是否影响明向、迎西或两个校区
- 如何在本机验证
- 是否需要补充实拍或现场核对

如果修改涉及视觉位置，请附上修改前后截图。涉及数据授权时，请在描述中说明授权范围。

## 本机检查

根据改动范围选择必要检查：

仓库使用 Git LFS 管理 Blender 工程和部分图片、场景二进制资源。首次克隆后安装 Git LFS 并运行 `git lfs install`。

```powershell
python -X utf8 tools/check_deliverables.py
python -X utf8 tools/verify_site.py
python -X utf8 tools/verify_walk.py
python -X utf8 tools/verify_shuttle.py
node tools/check_traffic.mjs
node tools/check_rooms.mjs
```

网页交互修改至少应在桌面、窄屏手机和横屏手机各检查一次。

## 代码风格

尽量保持现有结构，不要把生成文件、临时调试文件和本机路径写进网页。新功能应优先使用现有的场景、状态和数据加载方式。


