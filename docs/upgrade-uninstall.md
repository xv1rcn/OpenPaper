# 桌面版升级、回退和卸载

适用于桌面测试版 0.1.0 → 0.1.1。升级替换应用，卸载保留个人数据。重装时请使用原系统账户和原数据路径。旧网页书库首次迁入请另看[迁移说明](library-migration.md)。

## 升级前

1. 保存草稿，正常退出所有 OpenPaper 窗口和后端。不要同时运行两个版本操作同一书库。
2. 找到实际数据目录。若设置了 `OPENPAPER_DATA_DIR`，以该路径为准。数据目录和备份都应位于安装目录之外。
3. 保留旧安装包，离线备份下表目录中的 `library/` 和 `config/`。备份包括论文、笔记、回收站、隐藏速读结果、偏好、阅读位置及密钥引用。系统凭据本身不在备份中。备份含私人内容，请妥善保管。

| 平台 | 默认数据目录 | 更新方式 |
| --- | --- | --- |
| macOS | `~/Library/Application Support/org.openpaper.desktop` | 退出后替换 OpenPaper.app |
| Windows | `%APPDATA%\org.openpaper.desktop` | 使用原账户运行新版 NSIS 安装器 |
| Linux | `$XDG_DATA_HOME/org.openpaper.desktop`，默认 `~/.local/share/org.openpaper.desktop` | 用包管理器升级同名、同架构的 open-paper 包 |

可手动复制上述两个目录，也可在源码仓库根目录运行以下命令。示例中的目标目录必须尚不存在。工具不自动执行备份，不合并已有目录，遇到符号链接、重解析点或校验不一致时停止。它会对比源文件复制前后和副本的 SHA-256，不复制 WebView 浏览缓存。检查剩余磁盘空间，至少能容纳一份完整副本。

```sh
python3 scripts/backup_desktop.py --source "$HOME/Library/Application Support/org.openpaper.desktop" --destination "$HOME/OpenPaper-before-0.1.1"
```

Windows PowerShell 示例

```powershell
py -3 scripts/backup_desktop.py --source "$env:APPDATA\org.openpaper.desktop" --destination "$HOME\OpenPaper-before-0.1.1"
```

## 首次打开与回退

0.1.0 的桌面书库没有格式标记。0.1.1 在桌面后端启动时先检查配置、阅读状态和元数据基本结构，再为无标记的兼容书库创建 `library/.openpaper-format.json`。当前格式号为 1，与应用版本分开维护。已有标记不受支持或文件解析失败时，桌面服务在迁移和扫描前退出。不要删除标记或改小版本号来绕过提示。此检查不验证每篇 PDF 和速读内容的完整性。

升级后核对论文数量、笔记、标签、已读状态、回收站、速读图片、阅读进度和模型配置。重启后再抽查一次。系统凭据库可能需要解锁或重新授权。

需要回退时，先退出并另存升级后的整个数据目录，以免丢掉升级后新增的论文。使用旧安装包和**升级前的备份副本**。把现有数据目录改名留存，再用同一个备份工具从备份复制到空缺的原路径。不要让旧版直接打开升级后的目录，0.1.0 无法识别格式标记。恢复旧配置不会撤销密钥轮换，失效的密钥引用需要重新配置。

```sh
python3 scripts/backup_desktop.py --source "$HOME/OpenPaper-before-0.1.1" --destination "$HOME/Library/Application Support/org.openpaper.desktop"
```

## 卸载和个人数据

- macOS 仅移走应用，Linux 卸载 open-paper，Windows 使用安装程序注册的卸载入口。不要使用第三方深度清理功能。
- **Windows 0.1.0 用户不要勾选删除应用数据。** 旧卸载器可能递归删除书库。0.1.1 的 NSIS 卸载器勾选此项会在移除程序前中止，需要重新运行并取消勾选。新版安装器禁用降级，旧安装器本身无法被追溯修复。
- 普通卸载保留书库、设置和系统凭据。如果要彻底移除密钥，先在应用设置中选择“清空配置”并核对结果。这也会清空速读配置。若提示凭据删除失败，先处理系统凭据库中的对应条目，必要时在服务商处撤销密钥。
- 完全清理是单独的人工操作。先确认备份可读，再核对实际路径及系统账户。不要把整个系统凭据库或其他应用的数据作为清理目标。重装后未找到论文时先排查路径和账户，不要覆盖原库。

## 维护者回归

使用可信构建、空白测试账户和临时数据。命令从仓库根目录执行，传入对应架构的旧包和新包。脚本使用合成 PDF、不请求模型、不读写真实 API 密钥。Windows 会执行真实安装和卸载，仅限无现存 OpenPaper 安装的隔离虚拟机。Linux 以普通用户在独立临时根目录使用 dpkg，读取宿主的软件包状态副本。不会往系统根目录安装。

```sh
python3 scripts/packaging/verify_upgrade.py app old/OpenPaper.app new/OpenPaper.app
python3 scripts/packaging/verify_upgrade.py deb old.deb new.deb
py -3 scripts/packaging/verify_upgrade.py nsis old.exe new.exe --isolated-vm
```

2026-12-18 本地实测，0.1.0 与 0.1.1 均使用书库格式 1。测试验证了数据保留及旧后端读回备份，不覆盖未来破坏性格式迁移。若格式需要变化，应先提供新旧数据样本、显式转换、失败回退和拒绝旧版写入的验证，再提高格式号。

| 平台 | 结果与边界 |
| --- | --- |
| macOS ARM64 | 旧 CI 应用与新版应用的临时副本完成替换、移除、重装和备份恢复。通过包内后端测试，未覆盖 Finder 和签名公证 |
| Windows 11 ARM64 | 从旧 CI x64 NSIS 升级至本地 MinGW x64 NSIS。静默安装、升级、卸载、重装、恢复均通过。另用独立 NSIS 测试程序模拟勾选删除数据，保护钩子中止执行。未手动操作卸载复选框 |
| Ubuntu 24.04 ARM64 | 两份本地 deb 通过解包测试及独立 dpkg 根目录的安装、覆盖升级、purge、重装和恢复。未覆盖系统级桌面集成 |

测试数据置于隔离的自定义目录。核对了 PDF 字节、标题、笔记、已读状态、标签、外观、模型端点及名称、页码和缩放。速读和回收站使用占位文件验证保留。默认用户目录、真实凭据跨版本复用、升级中断和磁盘故障仍需专项测试。
