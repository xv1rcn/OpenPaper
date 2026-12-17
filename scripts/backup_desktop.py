"""Copy an offline OpenPaper desktop profile into a new, verified directory."""
import argparse
import hashlib
from pathlib import Path
import shutil
import stat
import tempfile


def inventory(root):
    files = {}
    for name in ('library', 'config'):
        path = root / name
        if name == 'config' and not path.exists() and not path.is_symlink():
            continue
        if not path.is_dir():
            raise ValueError(f'缺少数据目录 {name}')
        pending = [path]
        while pending:
            item = pending.pop()
            info = item.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError('拒绝复制符号链接或 Windows 重解析点')
            key = item.relative_to(root)
            if stat.S_ISDIR(info.st_mode):
                files[key] = None
                pending.extend(item.iterdir())
            elif stat.S_ISREG(info.st_mode):
                digest = hashlib.sha256()
                with item.open('rb') as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b''):
                        digest.update(block)
                files[key] = digest.digest()
            else:
                raise ValueError('发现非普通文件')
    return files


def copy_profile(source, destination):
    source = Path(source).expanduser().resolve(strict=True)
    destination = Path(destination).expanduser().absolute()
    resolved = destination.resolve()
    if destination.exists() or destination.is_symlink() or source in resolved.parents:
        raise ValueError('请使用数据目录之外、尚不存在的目标目录')
    before = inventory(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix='.openpaper-copy-') as tmp:
        staged = Path(tmp) / 'profile'
        staged.mkdir(mode=0o700)
        for relative, digest in before.items():
            target = staged / relative
            if digest is None:
                target.mkdir(mode=0o700)
            else:
                shutil.copy2(source / relative, target, follow_symlinks=False)
        if inventory(staged) != before or inventory(source) != before:
            raise ValueError('复制时文件发生变化或校验失败，请完全退出应用后重试')
        if destination.exists() or destination.is_symlink():
            raise ValueError('目标已存在，未覆盖')
        staged.rename(destination)
    return destination


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--destination', required=True)
    args = parser.parse_args()
    try:
        print('已复制并校验', copy_profile(args.source, args.destination))
    except (OSError, ValueError) as exc:
        parser.exit(1, f'复制失败：{exc}\n')
