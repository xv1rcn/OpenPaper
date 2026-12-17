use std::sync::atomic::{AtomicBool, AtomicU16, Ordering};
use tauri::{AppHandle, Manager};

#[derive(Default)]
pub struct Lifecycle {
    pub port: AtomicU16,
    pub ui_ready: AtomicBool,
    pub failed: AtomicBool,
    pub approved_exit: AtomicBool,
}

pub fn status_url(failed: bool) -> tauri::Url {
    let (title, message, action) = if failed {
        (
            "无法连接本地服务",
            "请重启应用后重试。已保存的论文和配置会保留。",
            "<a href='https://openpaper.invalid/restart'>重启应用</a>",
        )
    } else {
        ("正在打开 OpenPaper", "正在启动本地服务…", "")
    };
    status_page(title, message, action)
}

pub fn incompatible_url() -> tauri::Url {
    status_page(
        "无法安全打开书库或配置",
        "数据格式较新或文件已损坏。请退出应用并备份数据，再使用兼容版本或恢复升级前的备份。原文件已保留。",
        "",
    )
}

fn status_page(title: &str, message: &str, action: &str) -> tauri::Url {
    let html = format!("<!doctype html><html lang='zh-CN'><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>OpenPaper</title><style>html{{color-scheme:light dark}}body{{font:16px/1.7 system-ui;margin:15vh auto;padding:24px;max-width:520px}}h1{{font-size:22px}}a{{color:inherit}}</style><h1>{title}</h1><p>{message}</p>{action}</html>");
    let encoded: String = html.bytes().map(|b| format!("%{b:02X}")).collect();
    format!("data:text/html;charset=utf-8,{encoded}")
        .parse()
        .unwrap()
}

fn is_service_url(url: &tauri::Url, port: u16) -> bool {
    port != 0
        && url.scheme() == "http"
        && url.host_str() == Some("127.0.0.1")
        && url.port() == Some(port)
        && url.username().is_empty()
        && url.password().is_none()
}

// WebKitGTK sends <a download> object URLs through the navigation policy.
// Match only this service's serialized origin and a canonical object identifier.
#[cfg(any(target_os = "linux", test))]
fn is_service_blob(url: &tauri::Url, port: u16) -> bool {
    if port == 0 || url.scheme() != "blob" {
        return false;
    }
    let prefix = format!("blob:http://127.0.0.1:{port}/");
    url.as_str()
        .strip_prefix(&prefix)
        .is_some_and(|id| uuid::Uuid::parse_str(id).is_ok_and(|uuid| uuid.to_string() == id))
}

pub fn allow_navigation(app: &AppHandle, url: &tauri::Url) -> bool {
    let state = app.state::<Lifecycle>();
    if url == &status_url(false) || url == &status_url(true) || url == &incompatible_url() {
        return true;
    }
    if state.failed.load(Ordering::SeqCst) && url.as_str() == "https://openpaper.invalid/restart" {
        state.approved_exit.store(true, Ordering::SeqCst);
        app.request_restart();
        return false;
    }
    let port = state.port.load(Ordering::SeqCst);
    #[cfg(target_os = "linux")]
    if state.ui_ready.load(Ordering::SeqCst) && is_service_blob(url, port) {
        // A download leaves the current document and its close guard in place.
        return true;
    }
    if !is_service_url(url, port) {
        return false;
    }
    match url.path() {
        "/desktop/ui-ready" => {
            state.ui_ready.store(true, Ordering::SeqCst);
            false
        }
        "/desktop/close-approved" => {
            state.approved_exit.store(true, Ordering::SeqCst);
            app.exit(0);
            false
        }
        "/desktop/restart-approved" => {
            state.approved_exit.store(true, Ordering::SeqCst);
            app.request_restart();
            false
        }
        _ => {
            state.ui_ready.store(false, Ordering::SeqCst);
            true
        }
    }
}

#[cfg(target_os = "macos")]
pub fn install_quit_menu(app: &AppHandle) -> Result<(), Box<dyn std::error::Error>> {
    use tauri::menu::MenuItem;
    // Tauri's macOS default app submenu ends with the native terminate:
    // action, which can quit before the WebView replies to a close request.
    let menus = app.menu().ok_or("missing macOS menu")?.items()?;
    let menu = menus
        .first()
        .and_then(|item| item.as_submenu())
        .ok_or("missing app menu")?;
    let items = menu.items()?;
    let quit = items
        .last()
        .and_then(|item| item.as_predefined_menuitem())
        .ok_or("missing Quit item")?;
    let guarded = MenuItem::with_id(app, "openpaper-quit", quit.text()?, true, Some("Cmd+Q"))?;
    menu.remove(quit)?;
    menu.append(&guarded)?;
    app.on_menu_event(|app, event| {
        if event.id().as_ref() == "openpaper-quit" && !request_close(app) {
            app.exit(0);
        }
    });
    Ok(())
}

pub fn request_close(app: &AppHandle) -> bool {
    let state = app.state::<Lifecycle>();
    if state.approved_exit.load(Ordering::SeqCst) || !state.ui_ready.load(Ordering::SeqCst) {
        return false;
    }
    if let Some(window) = app.get_webview_window("main") {
        // Vue handles confirmation without giving the remote page general Tauri IPC.
        if window
            .eval("window.dispatchEvent(new Event('openpaper-close-request'))")
            .is_ok()
        {
            return true;
        }
    }
    false
}

pub fn backend_failed(app: &AppHandle) {
    let state = app.state::<Lifecycle>();
    state.failed.store(true, Ordering::SeqCst);
    if let Some(window) = app.get_webview_window("main") {
        if state.ui_ready.load(Ordering::SeqCst) {
            // Preserve drafts in the current page. Restart is an explicit action.
            let _ = window.eval("window.dispatchEvent(new Event('openpaper-backend-stopped'))");
        } else {
            let _ = window.navigate(status_url(true));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn object_urls_require_current_origin_and_canonical_id() {
        let id = "a9a06a49-165f-48cc-a22b-049dd01c790d";
        let valid = format!("blob:http://127.0.0.1:54321/{id}");
        let url = valid.parse().unwrap();
        assert!(is_service_blob(&url, 54321));
        assert!(!is_service_blob(&url, 0));
        assert!(!is_service_blob(&url, 54322));
        assert!(!is_service_url(&url, 54321));
        for candidate in [
            format!("blob:http://example.com:54321/{id}"),
            format!("blob:http://127.0.0.1:54321@other.test/{id}"),
            format!("blob:null/{id}"),
            format!("{valid}/desktop/close-approved"),
            format!("{valid}?query"),
            format!("{valid}#fragment"),
            valid.replace(id, "bad-id"),
        ] {
            assert!(!is_service_blob(&candidate.parse().unwrap(), 54321));
        }
    }

    #[test]
    fn lifecycle_actions_are_restricted_to_current_service_origin() {
        assert!(is_service_url(
            &"http://127.0.0.1:54321/desktop/close-approved"
                .parse()
                .unwrap(),
            54321
        ));
        for candidate in [
            "http://127.0.0.1:54322/desktop/close-approved",
            "https://127.0.0.1:54321/",
            "http://localhost:54321/",
            "http://example.com:54321/",
            "http://user@127.0.0.1:54321/",
            "data:text/html,hello",
        ] {
            assert!(!is_service_url(&candidate.parse().unwrap(), 54321));
        }
        assert!(!is_service_url(
            &"http://127.0.0.1:54321/".parse().unwrap(),
            0
        ));
    }
}
