"""Exercise two trusted releases with disposable data. NSIS requires an isolated VM."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess

if __package__:
    from .acceptance_backend import seed, check
    from .bundle_temp import temporary_bundle, remove_bundle
else:
    from acceptance_backend import seed, check
    from bundle_temp import temporary_bundle, remove_bundle


def snapshot(root):
    return {p.relative_to(root): hashlib.sha256(p.read_bytes()).digest()
            for p in root.rglob('*') if p.is_file()}


def installed_version():
    import winreg
    key = r'Software\Microsoft\Windows\CurrentVersion\Uninstall\OpenPaper'
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
            try:
                handle = winreg.OpenKey(hive, key, 0, winreg.KEY_READ | view)
            except FileNotFoundError:
                continue
            with handle:
                return winreg.QueryValueEx(handle, 'DisplayVersion')[0]
    return None


def dpkg(dest, *args):
    # Only run against a fresh, private root. Import dependency metadata, never
    # package scripts, triggers or the real package manager's writable state.
    if os.geteuid() == 0 or not dest.is_absolute() or dest == Path('/'):
        raise RuntimeError('Run as a regular user with a private temporary root')
    db = dest / 'var/lib/dpkg'
    if not db.exists():
        db.mkdir(parents=True)
        shutil.copyfile('/var/lib/dpkg/status', db / 'status')
    subprocess.run(['dpkg', f'--root={dest}', f'--admindir={db}',
                    f'--log={dest}/dpkg.log', '--force-not-root', *args],
                   check=True, timeout=180)


def install(kind, package, dest):
    if kind == 'nsis':
        # /D must be the last argument and unquoted. Avoid desktop shortcuts.
        subprocess.run(f'"{package}" /S /NS /D={dest}', check=True, timeout=240)
        version = installed_version()
        if not version or not (dest / 'openpaper-desktop.exe').is_file():
            raise RuntimeError('Installation missing or redirected')
    elif kind == 'app':
        if dest.exists():
            remove_bundle(dest)
        shutil.copytree(package, dest, symlinks=True)
        with (dest / 'Contents/Info.plist').open('rb') as stream:
            info = plistlib.load(stream)
        assert info['CFBundleIdentifier'] == 'org.openpaper.desktop'
        version = info['CFBundleShortVersionString']
    else:
        name = subprocess.check_output(['dpkg-deb', '-f', package, 'Package'], text=True)
        if name.strip() != 'open-paper':
            raise RuntimeError('Expected OpenPaper deb')
        dpkg(dest, '--install', package)
        version = subprocess.check_output(
            ['dpkg-query', f'--admindir={dest}/var/lib/dpkg', '-W',
             '-f=${Version}', 'open-paper'], text=True).strip()
    exe = 'openpaper-backend.exe' if kind == 'nsis' else 'openpaper-backend'
    helper, = dest.rglob(exe)
    print('Installed payload', version, flush=True)
    return helper.parent, version


def uninstall(kind, dest):
    if kind == 'nsis':
        subprocess.run(f'"{dest / "uninstall.exe"}" /S _?={dest}', check=True, timeout=180)
        if installed_version() or (dest / 'openpaper-desktop.exe').exists():
            raise RuntimeError('NSIS uninstall incomplete')
    if kind == 'deb':
        dpkg(dest, '--purge', 'open-paper')
        if list(dest.rglob('openpaper-backend')) or list(dest.rglob('openpaper-desktop')):
            raise RuntimeError('Debian removal incomplete')
        return
    # _?= leaves the uninstaller itself behind.
    if dest.exists():
        remove_bundle(dest)


def exercise(kind, previous, candidate, root):
    data = root / '用户数据'
    data.mkdir()
    dest = root / 'OpenPaper'
    old, before = install(kind, previous, dest)
    expected = seed(old, data)
    for relative in ('library/.recycle_bin/keep', 'library/papers/.quick_reading_cache/keep'):
        path = data / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'preserve')
    backup = root / 'backup'
    shutil.copytree(data, backup)
    original = snapshot(backup)
    rollback = root / 'previous'
    shutil.copytree(old, rollback, symlinks=True)

    new, after = install(kind, candidate, dest)
    assert tuple(map(int, before.split('.'))) < tuple(map(int, after.split('.')))
    assert snapshot(data) == original
    check(new, data, expected)
    marker = data / 'library/.openpaper-format.json'
    assert json.loads(marker.read_text())['schemaVersion'] == 1
    assert all((data / p).read_bytes() == b'preserve' for p in original if p.name == 'keep')
    saved = snapshot(data)
    uninstall(kind, dest)
    assert snapshot(data) == saved
    new, version = install(kind, candidate, dest)
    assert version == after and snapshot(data) == saved
    check(new, data, expected)
    saved = snapshot(data)
    uninstall(kind, dest)
    assert snapshot(data) == saved
    restored = root / 'restored'
    shutil.copytree(backup, restored)
    check(rollback, restored, expected)
    assert snapshot(backup) == original
    print(f'{kind} {before} -> {after}: upgrade, removal, reinstall and backup restore passed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=('app', 'deb', 'nsis'))
    parser.add_argument('previous', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--isolated-vm', action='store_true')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Assertions must be enabled')
    if args.kind == 'nsis':
        if os.name != 'nt' or not args.isolated_vm or installed_version() is not None:
            parser.error('Use a disposable Windows VM without an existing installation')
    with temporary_bundle('openpaper-upgrade-') as temp:
        try:
            exercise(args.kind, args.previous.resolve(strict=True),
                     args.candidate.resolve(strict=True), Path(temp))
        finally:
            dest = Path(temp) / 'OpenPaper'
            if args.kind == 'nsis' and (dest / 'uninstall.exe').is_file() and installed_version():
                uninstall(args.kind, dest)


if __name__ == '__main__':
    main()
