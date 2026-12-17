"""Check persistent desktop data before bootstrap can rewrite user files."""
import json
from pathlib import Path

from backend.settings.preferences import PreferencesStore
from backend.settings.store import SettingsError
from backend.settings.view_state import ViewStateStore

# 0.1.0 used this layout without a marker. Only bump for incompatible changes.
LIBRARY_FORMAT = 1
MARKER = ".openpaper-format.json"


def prepare_desktop_data(paths, settings):
    root = Path(paths.library_root)
    marker = root / MARKER
    try:
        if marker.is_symlink():
            raise ValueError()
        try:
            version = json.loads(marker.read_text(encoding="utf-8"))["schemaVersion"]
        except FileNotFoundError:
            version = None
        else:
            if type(version) is not int or version != LIBRARY_FORMAT:
                raise ValueError()

        # Use the same parsers as the API. Reading settings never opens the vault.
        config = settings.path.parent
        for store in (settings, PreferencesStore(config), ViewStateStore(config)):
            if store.path.is_symlink():
                raise ValueError()
            store.read()
        for path in (Path(paths.metadata), root / "metadata.json"):
            if path.is_symlink():
                raise ValueError()
            try:
                entries = json.loads(path.read_text(encoding="utf-8"))
            except FileNotFoundError:
                continue
            if not isinstance(entries, dict) or not all(isinstance(v, dict) for v in entries.values()):
                raise ValueError()
            break
    except (KeyError, TypeError, ValueError, SettingsError) as exc:
        raise SettingsError("书库或配置格式不受支持，请使用兼容版本或恢复备份。") from exc

    if version is None:
        root.mkdir(parents=True, exist_ok=True)
        with marker.open("x", encoding="utf-8") as stream:
            json.dump({"schemaVersion": LIBRARY_FORMAT}, stream)
