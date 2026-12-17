# 桌面化 PR 收尾清单

## 2026-12-18 · Draft PR 验收状态

目标为 `RunminG-Lab/OpenPaper:main`，基线为 `4ac7205`。下表为 fork 提交 `49c256c` 的实际结果。后续文档提交和上游 PR 检查独立计数。

| 工作流 | 验证范围 |
| --- | --- |
| [前端通过](https://github.com/xv1rcn/OpenPaper/actions/runs/50075440420) | 生产构建、9 项单元测试、27 项 Chromium 测试 |
| [后端通过](https://github.com/xv1rcn/OpenPaper/actions/runs/50075440545) | Windows、macOS、Ubuntu 各跑 Python 3.10 和 3.12。Windows 本地受符号链接权限影响的 5 项在 CI 的 Python 3.12 上均通过，另有 1 项按平台跳过 |
| [桌面构建通过](https://github.com/xv1rcn/OpenPaper/actions/runs/50075440429) | macOS ARM64 app、Windows x64 NSIS、Linux amd64 deb。覆盖 Rust 生命周期测试和包内后端回归 |

三包 SHA-256 和 macOS 原始应用签名失败记录见[原生验收](native-acceptance.md)。保留 Draft，先请上游审阅数据迁移和运行时边界。

[0.1.0 → 0.1.1 本地升级验收](upgrade-uninstall.md)已覆盖三平台程序替换和卸载后重装。旧 CI 的结果只对应原提交。

## macOS 测试签名

旧版 `49c256c` 的签名故障保留在历史验收记录中。0.1.1 测试包改用 Tauri ad hoc 签名，打包时校验完整应用和冻结后端，并在解压后复验。详见[签名验证步骤](../desktop/README.md#macos-签名验证)。正式发行仍需开发者身份与 Apple 公证。

## 范围

本 PR：单用户本地应用、Vue 统一入口、Tauri/Python 打包与生命周期、系统凭据库、配置持久化、旧入口兼容、PDF.js、数据迁移及回归。

后续 PR：阅读器信息架构、文章式方法/实验正文、三种阅读视图、工具栏重设计、生成 schema 优化。原型与设计已保存为 `feat/reader-redesign` / `cf0e3aa`，不得混入本 PR。

## 本地已完成

- 旧数据离线复制工具与迁移说明；拒绝覆盖和符号链接，保留原库，测试迁移后正常 bootstrap。
- macOS FSEvents 崩溃的独立最小复现；macOS 默认轮询，保留显式原生诊断开关。
- 启动状态和失败页；后端退出监测与草稿保留；原生关闭/重启确认桥接，固定 origin 限制，退出等待进程释放配置锁。
- 文档修正，不再把三平台安装包写成未实现，不再把真实 macOS 模型调用写成未验证。

## 合入前仍需证据

- macOS P0、P1 已分阶段通过。用同一构建复核原生启动、异常恢复、草稿保护和退出。
- Ubuntu ARM64 原生阅读、下载、文件定位、导入和故障恢复分阶段通过。修复 WebKitGTK 2.48 缺少 Map 方法以及 Linux 拦截 Blob 下载的问题。已测隔离 Secret Service，仍需补验默认登录密钥环和系统安装。详见[平台记录](native-acceptance.md)。
- Windows 11 ARM64 上的 x64 便携版已测 WinVault、阅读、两次 PDF 下载、重新导入、资源管理器定位和异常恢复。四轮退出和临时文件清理通过。需补同等高负载和最新 MSVC / NSIS 构建验证。
- 已检查三种合成缓存和超长图表导出。真实历史库的异构数据覆盖有限。

## 发布前事项（不等于代码 PR 阻塞项）

发行签名和 macOS 公证、跨版本安装升级、平台卸载后数据策略及 Linux 更旧发行版兼容。安装包跨版本证据及未覆盖的场景见[升级与卸载](upgrade-uninstall.md)。

## 建议审阅顺序

1. backend/runtime、配置与凭据、安全边界及迁移。
2. desktop/src 生命周期、动态端口与资源打包、CI。
3. frontend 统一入口及旧功能迁移、草稿保护与错误反馈。
4. 测试、数据兼容性、开发与验收说明。

代码规模较大，应明确本 PR 是架构迁移，并将阅读器重新设计保持独立。不能在实机证据补齐前宣称三平台全面可用。

详见[书库迁移与回退](library-migration.md)、[原生验收记录](native-acceptance.md)和[PR 描述](pull-request-draft.md)。
