import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from scripts.backup_desktop import copy_profile
from scripts.migrate_library import migrate
from backend.runtime.compatibility import MARKER, prepare_desktop_data
from backend.runtime.paths import RuntimePaths
from backend.settings.store import SettingsError, SettingsStore


class UpgradeTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.library = self.root / 'library'
        self.paths = RuntimePaths.resolve(self.library)
        self.settings = SettingsStore(self.root / 'config')
        self.marker = self.library / MARKER

    def write(self, path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes()
                for p in self.root.rglob('*') if p.is_file()}

    def test_unmarked_library_adopted_once_without_rewriting_user_files(self):
        self.write(Path(self.paths.metadata), '{"paper.pdf":{"notes":"笔记"}}')
        self.write(self.settings.path, json.dumps(dict(schemaVersion=1, revision='keep',
                                                       provider={}, credentialRef='a'*32)))
        self.write(self.library / '.recycle_bin/item', 'preserve')
        before = self.snapshot()
        prepare_desktop_data(self.paths, self.settings)
        self.assertEqual(json.loads(self.marker.read_text()), {'schemaVersion': 1})
        before[self.marker.relative_to(self.root)] = self.marker.read_bytes()
        self.assertEqual(before, self.snapshot())
        prepare_desktop_data(self.paths, self.settings)
        self.assertEqual(before, self.snapshot())

    def test_invalid_or_future_format_blocks_all_writes(self):
        config = self.settings.path.parent
        for path, data in [
            (self.marker, '{"schemaVersion":true}'),
            (self.marker, '{'),
            (Path(self.paths.metadata), '[]'),
            (self.library / 'metadata.json', '{"paper.pdf":null}'),
            *[(config / name, '{"schemaVersion":2}') for name in
              ('settings.json', 'preferences.json', 'view-state.json')],
        ]:
            with self.subTest(path=path):
                self.write(path, data)
                before = self.snapshot()
                with self.assertRaises(SettingsError):
                    prepare_desktop_data(self.paths, self.settings)
                self.assertEqual(before, self.snapshot())
                path.unlink()

    def test_future_library_stops_before_bootstrap_or_scan(self):
        self.write(self.marker, '{"schemaVersion":2}')
        self.write(Path(self.paths.metadata), '{"missing.pdf":{"notes":"keep"}}')
        before = self.snapshot()
        result = subprocess.run(
            [sys.executable, '-m', 'backend', '--desktop', '--ready-json', '--port', '0',
             '--library-root', str(self.library), '--config-root', str(self.settings.path.parent)],
            env=dict(os.environ, OPENPAPER_DESKTOP_TOKEN='a'*32, PYTHONUTF8='1'),
            input=b'', capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b'incompatible_data', result.stdout)
        self.assertNotIn(b'"ready"', result.stdout)
        self.assertEqual(before, self.snapshot())

    def test_migration_preserves_future_version_guard(self):
        self.write(self.marker, '{"schemaVersion":2}')
        self.write(Path(self.paths.metadata), '{}')
        target = self.root / 'copy'
        migrate(self.library, target)
        with self.assertRaises(SettingsError):
            prepare_desktop_data(RuntimePaths.resolve(target), self.settings)

    def test_offline_copy_and_restore(self):
        source = self.root / 'source'
        for name in ('library/papers/.quick_reading_cache/item',
                     'library/.recycle_bin/deleted', 'library/.openpaper-format.json',
                     'config/settings.json', 'config/view-state.json'):
            self.write(source / name, 'data')
        self.write(source / 'unrelated', 'private')
        backup = copy_profile(source, self.root / 'backup')
        restored = copy_profile(backup, self.root / 'restored')
        self.assertFalse((backup / 'unrelated').exists())
        for path in backup.rglob('*'):
            if path.is_file():
                self.assertEqual((restored / path.relative_to(backup)).read_bytes(), b'data')
        self.assertEqual(len([p for p in restored.rglob('*') if p.is_file()]), 5)
        for target in (backup, source / 'nested'):
            with self.assertRaises(ValueError):
                copy_profile(source, target)

    def test_backup_rejects_changes_and_publishes_no_partial_copy(self):
        from unittest.mock import patch
        self.write(Path(self.paths.metadata), '{}')
        with patch('scripts.backup_desktop.shutil.copy2'):
            with self.assertRaises(ValueError):
                copy_profile(self.root, self.root.parent / (self.root.name + '-copy'))
        self.assertFalse((self.root.parent / (self.root.name + '-copy')).exists())
