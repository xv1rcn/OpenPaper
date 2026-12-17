# 标题

Introduce a local desktop application with Vue, Tauri, and a bundled Python backend

# 描述

The application previously relied on standalone browser pages and browser-local configuration. This change provides a unified Vue library and reader, persistent local settings, OS credential storage, and a Tauri desktop application with a bundled Python backend. Existing browser startup remains available, and legacy page URLs redirect to the new frontend.

The desktop host starts an authenticated loopback service on a dynamic port, manages its shutdown, reports startup/runtime failures, and asks before discarding unsaved edits. User data is stored outside the installation directory. An offline migration utility copies legacy libraries into a new destination without overwriting existing libraries or copying credential references.

## Scope

- Vue library, settings, import/export, statistics, recycle bin and PDF.js reader replacing the legacy frontend.
- Persistent preferences and reader state; API keys stored through OS credential adapters.
- Tauri/Python lifecycle, loopback session isolation and packaged runtime resources.
- macOS app, Windows NSIS and Ubuntu 24.04 deb test artifacts.
- Legacy data migration, compatibility redirects, automated tests and documentation.

The planned reader information-architecture redesign is excluded and preserved on `feat/reader-redesign`.

## Validation

For code commit `7d21b1f`:

- Frontend: 9 unit tests and 26 browser workflows passed.
- Backend: Windows, macOS and Linux with Python 3.10/3.12 passed.
- Desktop: all three platform package jobs passed, including lifecycle origin restriction tests and packaged backend verification.
- Local macOS: 81 backend tests, frontend production build, Rust lifecycle test and packaged integration acceptance passed.
- Packaged acceptance covers import/deduplication, metadata, settings, reader state, restart and same-version executable replacement. It does not establish cross-version upgrade safety.

CI: [frontend](https://github.com/xv1rcn/OpenPaper/actions/runs/45099701351), [backend](https://github.com/xv1rcn/OpenPaper/actions/runs/45099701177), [desktop](https://github.com/xv1rcn/OpenPaper/actions/runs/45099701271).

## Remaining acceptance and release limits

Release packages from 784f850 passed local packaged-backend regression on macOS ARM64, Ubuntu ARM64 (extracted deb) and Windows 11 ARM64 (x64 MinGW NSIS install and uninstall). The NSIS test now retries transient locks on the uninstaller. Local results include 27 Chromium tests, 9 frontend unit tests, 2 Rust tests and 86 backend tests each on macOS and Ubuntu. Windows had 80 passes, one skip and five symlink privilege errors. Manual desktop dispatch recovered after the initial HTTP 422. Check all three workflows on the latest push. The earlier CI runs do not validate these packages.

On December 17, native macOS checks passed in stages after local fixes for startup, session redirects, Cmd+Q and truncated figure descriptions. Checks covered multi-page reading, restart persistence, Finder selection, three synthetic cache variants and PDF/PPTX downloads. All 80 numbered samples survived export and rendering. Local backend tests passed (82). The CI runs above predate these changes. Keep this PR in draft pending fresh CI, a single-build retest and the remaining platform checks below.

On Ubuntu 24.04 ARM64, the PDF.js compatibility build restored native rendering on WebKitGTK 2.48. A regression test reproduced the missing `getOrInsertComputed` error on the old assets. The Linux navigation handler now accepts canonical object URLs from the active local service once the UI is ready. Native tests across successive builds covered page restoration, search, file selection in Nautilus, downloads, PDF reimport, draft protection, recovery and exit. Both exports retained all 80 numbered groups. The final extracted deb passed packaged checks. Secret Service passed in an isolated session with a temporary keyring. The desktop login keyring remained locked. System installation and the default keyring remain pending.

On Windows 11 ARM64, the portable x64 MinGW build passed staged WebView2 and WinVault checks. We isolated Edge printing, shortened shutdown polling and added bounded retries for locked files in packaging tests. Two native PDF downloads retained all 80 groups. Reimport, Explorer selection and recovery after backend failure passed. Four shutdown and cleanup runs passed despite transient file locks. The original high load was not reproduced. Retest with an updated MSVC / NSIS build. Six targeted Windows tests and 86 macOS backend tests passed. Five tests in an earlier Windows suite required unavailable symlink privileges.

Artifacts are unsigned test builds. macOS notarization, cross-version installer upgrades, uninstall data policies and older Linux distribution compatibility are not established. PDF export needs an installed Chrome/Edge/Chromium; PDF reading uses bundled PDF.js. macOS defaults to polling file observation after an isolated FSEvents startup/shutdown crash was reproduced.

See `docs/library-migration.md`, `docs/native-acceptance.md` and `docs/pr-readiness.md` for migration, acceptance criteria and remaining evidence.
