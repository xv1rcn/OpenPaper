# OpenPaper 工作索引与下一步

2026-12-18 更新。提交 `49c256c` 的[三组 CI](pr-readiness.md) 均已通过。三平台 CI 测试包与本地构建的架构和签名情况见[原生验收记录](native-acceptance.md)。

## 从哪里接手

| 工作线 | 已确认的基线 | 后续处理 |
| --- | --- | --- |
| 桌面化 | `xv1rcn:feat/desktop-foundation` → `RunminG-Lab:main`，基线 `4ac7205` | 以 Draft PR 收集架构、数据迁移与兼容性反馈 |
| 阅读器 | `feat/reader-redesign`，本地与 fork 均为 `cf0e3aa`，从 `db2d969` 分出 | 保持独立。该原型缺少分叉后的桌面恢复改动，后续整合时重点回归编辑对话框、样式和退出保护 |

验收前请核对包的来源和架构。CI 产物与本地构建分别记录，不能互换验收结果。

| 要解决的问题 | 先看哪里 |
| --- | --- |
| 为什么采用单用户桌面架构 | [桌面架构](architecture/0001-local-desktop.md) · [AI 调用边界](architecture/0002-ai-boundary.md)。Vue + Vite 共用界面，Tauri 管理 Python 服务，保留浏览器启动。Readest 仅作交互参考，暂缓 LangChain 适配 |
| 如何启动、构建与排查 | [开发与验证](development.md) · [迭代沿革](implementation-plan.md)。界面在 `frontend/src/`，宿主在 `desktop/src/`，服务在 `backend/`，打包验证在 `scripts/packaging/` |
| 旧功能和个人数据怎么处理 | [旧入口功能对照](migration-checklist.md) · [书库复制与回退](library-migration.md) · [迁移工具](../scripts/migrate_library.py)。入口统一与个人书库迁移是两个独立步骤，验收不迁移个人库 |
| 为什么调整设置和反馈 | [提示语审查及实施记录](interface-messaging-audit.md)。外观与速读归入设置，减少常驻说明，保留可操作的失败提示 |
| 哪些结论有证据 | [桌面测试包验收](desktop-acceptance.md) 记录历史观察，[原生验收](native-acceptance.md) 记录新实测，[PR 收尾清单](pr-readiness.md) 汇总 CI 链接与缺口，[PR 描述](pull-request-draft.md) 用于对外说明 |

## 验证边界

- 11 月 23 日 macOS 原生应用已验证单页 PDF、真实模型速读、退出重开后缓存恢复和凭据复用。12 月 17 日补验异常恢复和草稿保护。
- CI 覆盖前端构建、9 项单测、27 项浏览器测试、后端六组矩阵及三平台打包。包内集成验证了同版本程序替换。0.1.0 → 0.1.1 另见[升级、备份与卸载](upgrade-uninstall.md)。
- 原生窗口故障恢复和草稿保护已分阶段测试，仍需用同一候选构建复核。

## 执行顺序与完成条件

1. **P0 · 已完成。** 原包失败，启动页、会话跳转和 macOS 退出菜单修复后分阶段通过 A–C。正式打包后用同一构建回归三项。
2. **P1 · macOS 已完成。** D 项及三种合成缓存通过。修复图表长说明截断、幻灯片续排和 PDF 空尾页后，核对了两种原生下载文件的渲染结果。
3. **P1 · Ubuntu 和 Windows 补验。** 在 Ubuntu 上补测系统安装和默认登录密钥环，在 Windows 上用 CI 的 NSIS 安装包复核高负载导出和退出。
4. **P2 · 上游审阅。** 在 Draft 阶段核对迁移、回退、凭据存储和生命周期边界，按[收尾清单](pr-readiness.md)补齐证据。

签名、公证、正式安装包升级、默认目录保留及更旧 Linux 发行版兼容性单列为发布前任务。

## 下一份 PR 的起点

先读 [阅读工作区设计决策](https://github.com/xv1rcn/OpenPaper/blob/cf0e3aa/docs/reader-design.md)，再看 [过渡排版记录](https://github.com/xv1rcn/OpenPaper/blob/cf0e3aa/docs/reading-layout.md)。离线可执行 `git show cf0e3aa:docs/reader-design.md`，无需切换分支。

用户指出“技术细节”卡片割裂、条目难读。第一轮用长论文和已有缓存把方法与实验组织成连续正文，区分论文证据和补充解释。再落实解读、对照、原文三种视图与工具栏，在 1024×768 下验证从结论跳到原文再返回时不丢阅读位置。原型仅覆盖部分排版，生成结构变更另做旧缓存兼容回归。
