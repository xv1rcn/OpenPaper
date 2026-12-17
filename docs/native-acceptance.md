# 原生生命周期验收

## 2026-12-18 · CI 构建 49c256c

[三平台打包](https://github.com/xv1rcn/OpenPaper/actions/runs/50075440429)已通过。macOS ARM64 任务早期因运行器不足取消，第三次构建成功。三份测试包均已下载，按包内 SHA-256 清单核对通过。本地目录为 `desktop/artifacts/ci-49c256c/`，产物不进 Git。

| CI 产物 | SHA-256 |
| --- | --- |
| OpenPaper-macos-arm64.tar.gz | `6783ed824044fd92241257d87942811b96d411aba3c111949a021a380189d566` |
| OpenPaper_0.1.0_x64-setup.exe | `2da747eeb3c14697d4deb08007a686ef59c43fc50b64bb5119038c6e59844072` |
| OpenPaper_0.1.0_amd64.deb | `7d99e5fa286f770f9ee482bdf5d395089a8d888e08c3d308a7aa49385241bcfb` |

macOS 外层 ZIP 的 SHA-256 与 GitHub 上传日志一致。解压后确认宿主为 ARM64，并从原包提取后端，在本机通过独立启动、会话、资源加载、关闭、PDF 导入去重、元数据、偏好、阅读进度、重启与同版本替换检查。未修改原始应用签名。对解压后的应用执行 `codesign --verify --strict --deep` 失败，提示 `code has no resources but signature indicates they must be present`。本次未验证 Finder 启动和 Gatekeeper 放行。下文临时签名通过的本地构建与此 CI 产物不同。

## 2026-12-17 · 三平台统一构建与包内回归

三个 Release 包使用提交 `784f850` 的源码、同一份前端生产构建和锁定的 Rust 依赖。后续修改只涉及验收脚本与文档。本地交付目录为 `desktop/artifacts/regression-784f850/packages/`，包含 SHA256SUMS.txt。以下结果仅适用于该批本地构建。

| 包 | 结果 |
| --- | --- |
| OpenPaper-macos-arm64.tar.gz | 原始 app 资源签名不完整。副本做 ad hoc 签名，重新解压后通过 codesign 深度严格检查与包内回归。未做 Developer ID 签名和公证 |
| OpenPaper_0.1.0_arm64.deb | Ubuntu 24.04 ARM64 虚拟机内构建，dpkg-deb 解包后回归通过。未安装到系统，默认登录密钥环仍待验 |
| OpenPaper_0.1.0_x64-setup.exe | x64 MinGW 宿主，Windows 内冻结后端，Tauri 跨平台生成未签名 NSIS。Windows 11 ARM64 上静默安装、包内回归、卸载和清理通过。首次卸载后 uninstall.exe 暂时被锁定，验收脚本改用有限重试后同一安装包通过，卸载项消失。未验证 MSVC 和更新器 |

三包都验证了移动到中文路径后的启动、会话、前端资源、PDF 导入与去重、元数据、配置、阅读进度、重启、同版本替换和退出。此次未重新逐项运行下文的图形界面故障注入和高负载导出流程。

本机前端构建、单元测试 9 项、Chromium 27 项、Rust 2 项通过。macOS 与 Ubuntu 后端各 86 项通过。Windows 86 项中 80 项通过，5 项因无权创建符号链接而报 WinError 1314，1 项跳过。未修改 Windows 系统权限。

GitHub 上推送后无对应运行记录，手动触发 Desktop build 两次均收到 HTTP 422（Actions has been disabled for this repository）。权限查询显示 enabled，工作流显示 active。重新启用后，手动请求返回 204，GitHub 为 `2f2ac93` 创建了[桌面构建](https://github.com/xv1rcn/OpenPaper/actions/runs/50075275734)。前后端测试使用 push 或 pull_request 触发。

2026-12-17 在 macOS 26.5.2（25F84）分阶段完成 A–D。原 Release 包失败，本地修复后通过。2026-11-26 的环境阻塞已解除。

## 2026-12-17 · Windows 11 ARM64 上的 x64 便携版

Parallels，Windows 11 10.0.26100.4349，WebView2 158.0.4370.61。基线为 `0696b3c` 加本地修改。使用 MinGW 交叉编译 x64 Release 宿主，Windows 内用 Python 3.12.10 和 PyInstaller 6.22.3 冻结 x64 后端。独立数据目录与 WebView2 配置，仅使用合成论文和临时凭据。未安装 NSIS，也未验证原生 ARM64 二进制或 MSVC 产物。

本轮候选包为 `desktop/artifacts/windows-x64/OpenPaper-0.1.0-windows-x64-p1.zip`。完整解压后运行 `app/openpaper-desktop.exe`。两端 SHA-256 均为 `eb5bd188f4cb1dc5f697d10753f3663e2d2bc867639371a8fd5b388ddbf84ade`。旧版 `-portable.zip` 不含本轮后端修复。

| 检查 | 实测和限制 |
| --- | --- |
| 阅读与凭据 | 初版窗口显示三篇论文、原文图形和 v3 缓存，ORCHIDMARK 命中 1/1 并高亮，更新后重开恢复 5/6。WinVaultKeyring 合成值跨进程读回、配置无明文、删除通过。冻结程序另跑独立凭据自检。未使用真实 API |
| PDF 超时 | 初版 Edge 在临时目录已写出 PDF，但原生窗口显示 120 秒超时，未下载。低负载复测旧版接口用时 7.22 秒，故障并非必现。Windows 打印改用独立标准流、禁用首次运行提示及后台模式，保留浏览器沙箱，配置目录移出书库。超时提示不再展示本机命令行 |
| 下载 | 新版在 Windows 原生阅读器两次导出，约 9 秒和 6 秒收到文件。下载目录映射至 Mac。同名追加 (1)，原件哈希不变。两份 PDF 各 5 页，初版 PPTX 12 张，提取文本均按序保留 01–80 组及 FIGEND。未逐页核对版式 |
| 重新导入和定位 | 系统文件选择器导入第一份下载，书库副本与原件 SHA-256 相同，资源管理器正确选中该副本 |
| 草稿与故障恢复 | Alt+F4 取消退出后测试草稿仍在。终止隔离后端后，编辑器提示无法保存并提供重启。默认选中取消，再次重启仍需确认。确认放弃测试草稿后恢复四篇论文。重启窗口一度未获焦点，切回后 Alt+F4 正常退出，复查 OpenPaper 进程数为 0 |
| 文件占用 | 初版进程退出后立即清理可复现 WinError 5，涉及 PIL、lxml 的 .pyd。验收脚本仅对 Windows 错误 5、32、145 进行有时限的退避重试，持续占用仍报错。新版四轮独立副本首次均有锁，随后 0.69–2.75 秒内清理成功 |
| 退出及重启 | 旧包在高负载下曾超过 15 秒。缩短 Windows 桌面监听批次和 HTTP 轮询间隔。新版四轮关闭 stdin 后 0.45–0.56 秒退出，均返回 0。原生窗口 Alt+F4 后约 1.4 秒内后端、宿主先后返回 0，立即重开恢复书库。未复现同等资源压力 |
| 自动验证 | 新版冻结后端冒烟、中文路径、导入去重、元数据、配置、阅读位置及同版本替换通过。Windows 导出与清理专项 6 项、Rust 2 项通过，Mac 后端 86 项通过。此前 Windows 全套 82 项中 5 项因创建符号链接缺权限报错，1 项 POSIX 信号测试按设计跳过。未更改系统权限 |

## 2026-12-17 · Ubuntu ARM64 部分通过

Parallels Ubuntu 24.04.3 ARM64，GNOME Wayland，WebKitGTK 2.48.3。基线为 `0696b3c` 加本地修改。使用临时数据目录和合成论文，按键操作并核对原生窗口、文件与进程。最终 Release 包为 `desktop/artifacts/ubuntu-arm64/OpenPaper_0.1.0_arm64-p1.deb`，Ubuntu 与 Mac 校验值一致，SHA-256 为 `716094ba6f93ff3a8405d40e67130eca2e7c60b021c94c86ba022aa22076bede`。无 -p1 后缀的上一版仅修复阅读，下载仍失败。仅解包测试，未系统安装。

| 检查 | 结果与证据 |
| --- | --- |
| 原生窗口 | 初版 debug deb 解包启动，书库显示 3 篇。用户点开 ubuntu-probe-v3 后，右侧 CACHE-V3-OK，左侧报“无法读取 PDF”。服务返回的 7318 字节与样本一致，PyMuPDF 可解析 6 页 |
| 定位与复测 | Xvfb 下 WebKitGTK 复现 getOrInsertComputed 未定义。PDF.js 主模块、查看器、样式和 worker 一并切到 legacy 构建后，前两页 pagerendered 均无报错。Tauri 原生窗口可见图形和 1/6，手动跳至第 5 页。诊断构建搜索 ORCHIDMARK 显示 1/1 并高亮，最终包重开恢复到 5/6 |
| 凭据 | 登录密钥环锁定，未重置。独立 D-Bus 会话及临时 GNOME 密钥环通过冻结后端自检，另用 SettingsStore 和 NativeVault 验证合成值跨进程读回、无明文落入配置及删除。总线不可用时保存失败并保留原配置。尚未验证默认桌面密钥环 |
| 打包与持久化 | Ubuntu Python 82 项、Rust 2 项通过。最终包 verify_bundle.py deb 通过，覆盖导入、去重、读回、元数据、偏好、阅读位置、重启及同版本替换 |
| 下载故障 | 两个按钮均未落盘。诊断版记录到 nav blob false。Linux 仅在 UI 就绪后放行当前回环服务端口下带规范 UUID 的 Blob 地址。Rust 用例覆盖错误端口、外部来源、伪造路径及查询和片段 |
| 原生下载 | 通过 OPENPAPER_BROWSER_PATH 指向临时 Chrome Headless Shell。试验版和最终包各下载一次 PDF 和 PPTX，最终包自动追加 (1)，原件哈希未变。两轮 PDF 各 6 页、PPTX 各 12 张，提取文本均按序包含 01–80 组和 FIGEND。未逐页检查排版 |
| 定位及导入 | 试验版编辑窗口打开所在目录，Nautilus 选中 ubuntu-probe-v3.pdf。最终包用 GNOME 文件选择器导入刚下载的 PDF，书库从 3 篇增至 4 篇，能打开 1/6，原件与书库副本 SHA-256 一致 |
| 运行中故障 | 最终包修改测试标题为 DRAFT，Alt+F4 弹确认，取消后保留。核对路径、父子进程和测试目录后只终止后端，编辑器内出现服务停止提示及重启按钮。取消重启仍见 DRAFT，确认放弃并重启后宿主和后端进程更新，4 篇论文与原始标题均在。另一次确认放弃修改并退出后无残留进程 |
| 启动失败及退出 | 将最终包宿主单独复制到无后端的测试目录，日志报告缺失，原生窗口显示无法连接本地服务。接回原包资源后选择重启应用，恢复 4 篇书库。无草稿时 Alt+F4，确认宿主与后端均退出 |
| 前端回归 | Mac 生产构建、类型检查、9 项单测和原 26 项 Chromium 流程通过。另跑 zzz_pdf.spec.ts 新增用例，在页面缺少 Map 和 WeakMap 的 getOrInsert 系列方法时，旧版无画布且报错，新版画布与文本层通过 |

后续在可解锁的测试账户补验默认登录密钥环和系统安装，不重置现有账户。最终统一构建再回归搜索及文件定位。

## D · macOS 阅读、下载和文件定位

基线为 `0696b3c` 加本地 P0、P1 修改。使用独立的 OPENPAPER_DATA_DIR 和三份六页合成文档，无个人库、密钥或模型调用。初测使用 P0 包，之后只更新冻结后端，最终包为 `desktop/artifacts/p1-macos/OpenPaper.app`。后端 SHA-256 为 `01c73557529858a0bcc046e14c85c59ebee204a067516187faa9191e3235feb4`。

| 检查 | 原生观察 |
| --- | --- |
| 阅读与恢复 | 前后翻页 1 → 2 → 1。ORCHIDMARK 命中 1/1 并定位第 5 页，NOTINPAPER 显示未找到。设 125% 后 ⌘Q，重开同篇为 5/6 和 125%。更新包后仍能恢复 4/6 和 125% |
| 引用 | 技术模块从第 5 页回跳第 3 页。图表按钮滚入视野后直接点击，连续三轮从第 3 页到第 4 页。辅助功能按编号操作屏幕外按钮偶有无响应，未验证读屏软件体验 |
| 缓存兼容 | v1 仅概要及要点，v2 使用 interpretation 旧字段和截图，v3 含页码引用及 80 组中文说明。三者在最终包可读。按扫描器实际小写 file_key 建缓存，混合大小写键的散列不匹配。版本号为合成样本标记，未遍历真实历史库 |
| 文件定位 | 编辑 → 打开所在目录，Finder 打开临时库 papers 并选中 P1-NoHd0d-v3.pdf |
| 下载 | 两轮均从应用内点击 PDF 和 PPTX，在 macOS 下载目录收到文件并移回测试目录。首轮两种格式均截断至第 14 组。阅读器实际能滚到第 80 组，辅助功能文本预览只到第 24 组 |

修复保留生成时的摘要限制，导出已有缓存时读取完整图表说明，兼容 core_figures。PPTX 将超长说明续排，PDF 允许跨页并避免空末页。最终原生下载样本的 PDF 为 5 页，图表位于 4–5 页。PPTX 为 12 张，图表位于 7–9 张。检查所有形状均在画布内。用独立 LibreOffice 配置和系统中文字体渲染，检查图像与正文。两种渲染结果去除换行、空白、页眉页脚后，第 01–80 组均与样本文字一致，FIGEND 可见。未在 PowerPoint 中验证。已截断的旧缓存无法借此恢复缺失文字。

本地后端 82 项、最终包冻结后端冒烟与集成验收通过。未重跑三平台 CI，未在最终包重复 P0 故障注入。

## 2026-12-17 实测记录

基线为 `0696b3c` 加本地未提交修改。使用独立标识的 Release 测试宿主、包内 Vue 资源和重新冻结的 Python 后端。通过 macOS 辅助功能树读取窗口、执行点击与 ⌘Q，按宿主路径、父子关系及临时库路径核对故障注入目标。

| 项目 | 故障与修复 | 原生复测结果 |
| --- | --- | --- |
| A | 原包创建窗口时因缺少 Tauri `webview-data-url` 中止（134）。启用后又复现重启进入 /app/ 报会话无效。HTML 请求改为先加载同源过渡页，再进入书库，保留 HttpOnly、SameSite=Strict 和来源限制 | 测试宿主 35509 可见“无法连接本地服务”，修复阻塞路径并点“重启应用”，新宿主 35669 显示全部论文 0 |
| B 设置 | 仅向 35669 的测试子进程 35674 发送 SIGTERM | 设置内显示停止提示。取消后仍为 native-unsaved-check，确认重启后模型名为空 |
| B 论文 | 系统选择器导入三页合成 PDF，仅向 36126 的子进程 36131 发送 SIGTERM | 编辑器内可重启，取消后保留 native-title-unsaved，确认后恢复 P0-native |
| C | 原生退出菜单直接终止应用，单次 ⌘Q 也会丢草稿。将 macOS 菜单退出改接现有关闭确认 | 模型、外观、论文标题均经关闭按钮和 ⌘Q 分别取消与确认，取消保留、确认丢弃。重复 ⌘Q 仅一组操作按钮。无草稿关闭正常，保存深色外观后立即 ⌘Q，重开仍为深色。每轮核对进程退出，所查日志无配置锁冲突 |

A、B 在菜单修复前测得，C 在修复后测得。默认标识候选包另测临时空库启动、模型草稿 ⌘Q 取消与确认，包内冒烟和集成验收通过。后端 81 项、Rust 1 项通过。未重跑跨平台 CI。候选包位于 `desktop/artifacts/p0-macos/OpenPaper.app`，宿主 SHA-256 为 `4cd47f4170ad25d9a298f01003c368ce0ee9891ab93e7bcffd96565103f1da0d`。原包未替换。

排查时按名称连接曾自动打开默认 Debug 书库，已正常退出，未在其中编辑、保存或注入故障。此后按独立标识复测。所有测试实例均已退出。

## 准备

使用含上述修复的独立测试包。先保存个人应用中的修改并正常退出 OpenPaper，防止单实例机制将测试启动转交给个人实例。不要终止不明归属的后端进程。Tauri 经 LaunchServices 重启时不能假定继承终端环境变量。本轮为测试副本单独配置了 Tauri identifier、同名 CFBundleIdentifier 及 Info.plist 的 LSEnvironment.OPENPAPER_DATA_DIR，指向临时目录。重启后核对后端的两个数据路径。默认标识候选包只用于不触发应用内重启的抽查。

在普通 macOS 终端、仓库根目录执行：

```sh
acceptance_root=$(mktemp -d /tmp/openpaper-native-XXXXXX)
app_executable="${TEST_APP:?请指定独立测试包绝对路径}/Contents/MacOS/openpaper-desktop"
printf '%s\n' "$acceptance_root"
```

所有测试只使用此临时目录。不要复制个人 config/settings.json，不需要填写 API Key 或调用模型。保留测试目录和日志到复核结束。

## A. 启动失败与恢复

```sh
printf 'blocked path\n' > "$acceptance_root/blocked"
OPENPAPER_DATA_DIR="$acceptance_root/blocked" "$app_executable" \
  > "$acceptance_root/startup.log" 2>&1 &
```

观察窗口是否由启动状态进入“无法连接本地服务”，且有“重启应用”入口。将阻塞文件改名，创建同名数据目录，再点击窗口内的重启：

```sh
mv "$acceptance_root/blocked" "$acceptance_root/blocked.fixture"
mkdir "$acceptance_root/blocked"
```

通过条件：失败时窗口可见且未直接消失；点击重启后进入空书库；数据仅写入临时目录。重启的进程 PID 可能变化，后续测试重新启动，不能沿用旧 PID。

正常退出测试应用后执行 B。

## B. 运行中后端退出及草稿保护

```sh
OPENPAPER_DATA_DIR="$acceptance_root/data" "$app_executable" \
  > "$acceptance_root/runtime.log" 2>&1 &
acceptance_host_pid=$!
printf 'test host PID: %s\n' "$acceptance_host_pid"
```

打开设置，在模型名称中填入 `native-unsaved-check`，不要保存。确认当前是测试空书库。仅查询上述测试宿主的直接子进程：

```sh
pgrep -P "$acceptance_host_pid" -fl openpaper-backend
```

确认输出唯一且为测试宿主的 openpaper-backend 后，使用输出中的准确 PID 终止该测试子进程。不要按名称批量终止进程。若无法确认归属，停止此步骤。

观察服务停止提示是否出现在设置对话框内，输入是否仍为 `native-unsaved-check`。点击重启，先取消，确认草稿和当前对话框保持不变；再次重启并确认，验证进入可用书库，放弃的草稿没有被保存。

补充：在论文编辑对话框内对临时论文修改标题，重复同样检查。重启后应显示最后一次已保存的标题，而不是丢弃的草稿。

## C. 正常关闭及退出确认

分别测试窗口关闭按钮与 ⌘Q：

1. 无草稿时正常退出，确认测试后端也结束。
2. 设置中修改模型名称但不保存，退出时取消，内容保留。
3. 再次退出并确认，宿主和后端结束；重新启动验证草稿未保存。
4. 外观选项和论文编辑草稿分别重复。
5. 重复按退出快捷键，不应叠加多个确认框。
6. 正常保存后立即退出并重启，已保存数据恢复；日志不出现配置锁冲突。

## D. 原生阅读与下载

只导入测试 PDF。检查多页翻页、搜索、缩放、原文引用回跳、关闭重开后非第一页恢复，以及文件定位。已有合成速读缓存可用于导出；不需要重新生成或使用真实密钥。导出失败时区分应用问题和缺少系统 Chrome/Edge/Chromium。

## 下轮复测空表

| 项目 | 操作与预期 | 实际结果 | 证据 | 状态 |
| --- | --- | --- | --- | --- |
| A | 启动失败可见，修复路径后重启成功 | 待执行 | — | 待测 |
| B | 后端退出不丢草稿，重启有确认 | 待执行 | — | 待测 |
| C | 关闭与 ⌘Q 的取消/确认均正确 | 待执行 | — | 待测 |
| D | 原生阅读、下载及状态恢复 | 待执行 | — | 待测 |

证据应记录应用提交、系统版本、窗口操作结果与必要日志；不要记录密钥、会话 Cookie 或 token。浏览器模拟协议测试、后端 API 测试和进程存活均不能单独证明原生交互通过。

Windows/Linux 使用相同验收任务，但必须在对应桌面会话执行。另行检查系统凭据库、WebView2/Secret Service 可用性、文件下载和文件管理器行为；在独立测试配置中填写合成凭据并清理，不能用内存替身声称系统凭据库已通过。
