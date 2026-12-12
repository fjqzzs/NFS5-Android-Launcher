# 安全反馈 · Security reports

安全问题请使用仓库 Security 页面中的私密报告入口。如果该入口尚未开启，请只在公开区请求启用私密反馈，不要发布漏洞细节、复现文件、个人信息或密钥。

只检查自己控制的本地目录。请勿在检查时并发替换目录、挂载点或链接。使用独立目录从已审阅源码构建 Android 工具，签名密钥保存在仓库外。

Use the repository’s private vulnerability reporting option under Security when available. If unavailable, ask for a private channel without disclosing details. Do not include credentials, private data or game files.

Only check local directories you control. Avoid concurrent changes to paths or mounts. Build the Android utility only from reviewed source in an isolated directory. Keep signing keys outside the checkout.

使用独立副本。启动器只校验目录结构和部分程序指纹，不能鉴定文件来源、安全性或授权。请自行确认程序和目录内依赖项可信。只向已核实的 Android 接收端发送目录位置。不要分享目录标识、自定义游戏编号、`.gamenative` 文件或完整报错日志。

Use a disposable copy. A filename or matching fingerprint is no guarantee of trust or authorization. Verify the runtime, installation and dependencies before launching. Only send a folder reference to a trusted component. Do not publish folder URIs, game IDs, metadata files or raw logs.
