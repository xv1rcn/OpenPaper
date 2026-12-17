# OpenPaper 工作索引与下一步

2026-12-17 更新。三平台统一构建见[包内回归记录](native-acceptance.md)，本地包在 `desktop/artifacts/regression-784f850/packages/`。GitHub Actions 已恢复手动触发。下文 P1 包只用于追溯历史验收。macOS P0 和 P1 在本地修复后分阶段通过。Ubuntu ARM64 已修复 PDF.js 兼容性和原生下载问题，桌面主流程分阶段通过。Windows 11 ARM64 上的 x64 便携版已通过 PDF 下载、临时文件清理和退出复测。详见[原生实测](native-acceptance.md)。历史 CI 和 `desktop/artifacts/p1-macos/OpenPaper.app` 均未覆盖最新阅读器修复。

## 从哪里接手

| 工作线 | 已确认的基线 | 后续处理 |
| --- | --- | --- |
| 桌面化 | `feat/desktop-foundation`，本地与 xv1rcn fork 均为 `0696b3c`。自 CI 基线 `7d21b1f` 起只改了四份文档 | 继续在此分支验收和修复。核对时 fork 和 RunminG-Lab 上游均未查到以此分支为来源的 PR |
| 阅读器 | `feat/reader-redesign`，本地与 fork 均为 `cf0e3aa`，从 `db2d969` 分出 | 保持独立。该原型缺少分叉后的桌面恢复改动，后续整合时重点回归编辑对话框、样式和退出保护 |

本地应用包位于 `desktop/target/release/bundle/macos/OpenPaper.app`。包存在，验收前仍要记录实际使用的构建来源。原会话为 2026-11-21 至 11-26 的《科研 | OpenPaper》。下面按用途列出维护入口，历史计划中的“下一轮”以本文和收尾清单为准。

| 要解决的问题 | 先看哪里 |
| --- | --- |
| 为什么采用单用户桌面架构 | [桌面架构](architecture/0001-local-desktop.md) · [AI 调用边界](architecture/0002-ai-boundary.md)。Vue + Vite 共用界面，Tauri 管理 Python 服务，保留浏览器启动。Readest 仅作交互参考，暂缓 LangChain 适配 |
| 如何启动、构建与排查 | [开发与验证](development.md) · [迭代沿革](implementation-plan.md)。界面在 `frontend/src/`，宿主在 `desktop/src/`，服务在 `backend/`，打包验证在 `scripts/packaging/` |
| 旧功能和个人数据怎么处理 | [旧入口功能对照](migration-checklist.md) · [书库复制与回退](library-migration.md) · [迁移工具](../scripts/migrate_library.py)。入口统一与个人书库迁移是两个独立步骤，验收不迁移个人库 |
| 为什么调整设置和反馈 | [提示语审查及实施记录](interface-messaging-audit.md)。外观与速读归入设置，减少常驻说明，保留可操作的失败提示 |
| 哪些结论有证据 | [桌面测试包验收](desktop-acceptance.md) 记录历史观察，[原生验收](native-acceptance.md) 记录新实测，[PR 收尾清单](pr-readiness.md) 汇总 CI 链接与缺口，[英文 PR 草稿](pull-request-draft.md) 用于对外说明 |

## 验证边界

- 11 月 23 日 macOS 原生应用已验证单页 PDF、真实模型速读、退出重开后缓存恢复和凭据复用。12 月 17 日补验异常恢复和草稿保护。
- 11 月 26 日记录显示，前端 9 项单测、26 项浏览器流程、后端六组矩阵及三平台打包通过。包内集成已覆盖同版本程序替换。跨版本升级和原生窗口行为需分别测试。本次整理未重跑 CI。
- 上次因桌面控制连接超时、System Events 报错和进程查询受限，未开始故障注入。该记录只说明当时环境受阻，应用行为仍待观察。

## 执行顺序与完成条件

1. **P0 · 已完成。** 原包失败，启动页、会话跳转和 macOS 退出菜单修复后分阶段通过 A–C。正式打包后用同一构建回归三项。
2. **P1 · macOS 已完成。** D 项及三种合成缓存通过。修复图表长说明截断、幻灯片续排和 PDF 空尾页后，核对了两种原生下载文件的渲染结果。
3. **P1 · Ubuntu 和 Windows 补验。** 用 `desktop/artifacts/ubuntu-arm64/OpenPaper_0.1.0_arm64-p1.deb` 验证系统安装和可解锁测试账户的默认凭据库。旧版无 -p1 后缀，下载会失败。Windows 早期便携包为 `desktop/artifacts/windows-x64/OpenPaper-0.1.0-windows-x64-p1.zip`。下一步用最新 MSVC / NSIS 构建复测，并补高负载下的导出和退出。
4. **P2 · 整理审阅材料。** 每个平台分别填写原生验收表，附提交、系统版本、预期、实测和脱敏证据。失败项先保留最小复现，修复后复测受影响流程并核对新提交的 CI。同步收尾清单和英文草稿，确认目标仓库与基线后再按授权创建 Draft。原生与兼容性缺口关闭后再转为可审阅。

签名、公证、跨版本升级、卸载数据策略及更旧 Linux 发行版兼容性单列为发布前任务。

## 下一份 PR 的起点

先读 [阅读工作区设计决策](https://github.com/xv1rcn/OpenPaper/blob/cf0e3aa/docs/reader-design.md)，再看 [过渡排版记录](https://github.com/xv1rcn/OpenPaper/blob/cf0e3aa/docs/reading-layout.md)。离线可执行 `git show cf0e3aa:docs/reader-design.md`，无需切换分支。

用户指出“技术细节”卡片割裂、条目难读。第一轮用长论文和已有缓存把方法与实验组织成连续正文，区分论文证据和补充解释。再落实解读、对照、原文三种视图与工具栏，在 1024×768 下验证从结论跳到原文再返回时不丢阅读位置。原型仅覆盖部分排版，生成结构变更另做旧缓存兼容回归。
