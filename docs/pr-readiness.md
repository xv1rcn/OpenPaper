# 桌面化 PR 收尾清单

## 2026-12-17 最终回归

[统一构建与实测](native-acceptance.md)覆盖 macOS app、Ubuntu deb 与 Windows NSIS。三包本地回归通过。Windows 全套仍有 5 项符号链接权限错误，GitHub Actions 已恢复手动触发。请按分支最新提交核对三组工作流。暂不标记可合入。

## 范围

本 PR：单用户本地应用、Vue 统一入口、Tauri/Python 打包与生命周期、系统凭据库、配置持久化、旧入口兼容、PDF.js、数据迁移及回归。

后续 PR：阅读器信息架构、文章式方法/实验正文、三种阅读视图、工具栏重设计、生成 schema 优化。原型与设计已保存为 `feat/reader-redesign` / `cf0e3aa`，不得混入本 PR。

## 本地已完成

- 旧数据离线复制工具与迁移说明；拒绝覆盖和符号链接，保留原库，测试迁移后正常 bootstrap。
- macOS FSEvents 崩溃的独立最小复现；macOS 默认轮询，保留显式原生诊断开关。
- 启动状态和失败页；后端退出监测与草稿保留；原生关闭/重启确认桥接，固定 origin 限制，退出等待进程释放配置锁。
- 文档修正，不再把三平台安装包写成未实现，不再把真实 macOS 模型调用写成未验证。
- 81 项后端测试通过（本轮未设置强制轮询环境变量），9 项前端单元测试及生产构建通过。Rust 生命周期 origin 限制测试通过。最新前端 CI 的 26 项浏览器流程与 9 项单元测试全部通过；后端 CI 的 Windows、Linux、macOS × Python 3.10/3.12 六组全部通过。

## 合入前仍需证据

- 历史提交 7d21b1f 的前端、后端及三平台桌面打包 CI 全部通过（2026-11-26 复核）。该结果未覆盖以下本地修复。
- 2026-12-17 [macOS P0、P1 实测](native-acceptance.md) 分阶段通过。需在包含本地修复的新构建上重新核对 CI 与原生流程。
- Ubuntu ARM64 原生阅读、下载、文件定位、导入和故障恢复分阶段通过。修复 WebKitGTK 2.48 缺少 Map 方法以及 Linux 拦截 Blob 下载的问题。已测隔离 Secret Service，仍需补验默认登录密钥环和系统安装。详见[平台记录](native-acceptance.md)。
- Windows 11 ARM64 上的 x64 便携版已测 WinVault、阅读、两次 PDF 下载、重新导入、资源管理器定位和异常恢复。四轮退出和临时文件清理通过。需补同等高负载和最新 MSVC / NSIS 构建验证。
- 已检查三种合成缓存和超长图表导出。真实历史库的异构数据覆盖有限。

## 发布前事项（不等于代码 PR 阻塞项）

发行签名和 macOS 公证、跨版本安装升级、平台卸载后数据策略及 Linux 更旧发行版兼容。当前只有重启和同版本程序替换自动化证据；NSIS 安装/卸载及 deb 解包验证的范围见 desktop-acceptance.md。

## 建议审阅顺序

1. backend/runtime、配置与凭据、安全边界及迁移。
2. desktop/src 生命周期、动态端口与资源打包、CI。
3. frontend 统一入口及旧功能迁移、草稿保护与错误反馈。
4. 测试、数据兼容性、开发与验收说明。

代码规模较大，应明确本 PR 是架构迁移，并将阅读器重新设计保持独立。不能在实机证据补齐前宣称三平台全面可用。

## 验证链接

- 前端（通过）：https://github.com/xv1rcn/OpenPaper/actions/runs/45099701351
- 后端六组矩阵（通过）：https://github.com/xv1rcn/OpenPaper/actions/runs/45099701177
- 三平台桌面包（全部通过）：https://github.com/xv1rcn/OpenPaper/actions/runs/45099701271
- 本地最新 macOS 应用包已重建，默认环境下包内冒烟和导入/保存/重启/同版本替换验收通过。

此前两个旧提交的桌面构建已取消，以释放资源给最新提交；取消不是成功。首次新增 E2E 的宿主信号模拟导致 Chromium 网络错误页，已改为保留文档的 204 响应模拟，最终 26 项通过。此模拟测试不是 Tauri 原生实机验证。

## 2026-11-26 原生验收尝试

应用控制连接再次超时；备用 System Events 返回 -10827，执行环境禁止查询进程。未启动故障注入、未终止个人应用或后端，个人论文库与模型配置未改动。可复现的隔离测试步骤见 [native-acceptance.md](native-acceptance.md)。PR 标题与描述草稿见 [pull-request-draft.md](pull-request-draft.md)，尚未发布 PR。
