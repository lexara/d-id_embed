import json
import os
import shutil
import time
from pathlib import Path


def ensure_asset_dirs(assets_root: str, asset_id: str) -> Path:
    base = Path(assets_root) / asset_id
    (base / "versions").mkdir(parents=True, exist_ok=True)
    (base / "active").mkdir(parents=True, exist_ok=True)
    return base


def new_version_dir(assets_root: str, asset_id: str) -> Path:
    base = ensure_asset_dirs(assets_root, asset_id)
    stamp = int(time.time() * 1000)
    version_dir = base / "versions" / f"v_{stamp}"
    version_dir.mkdir(parents=True, exist_ok=True)
    (version_dir / "textures").mkdir(exist_ok=True)
    return version_dir


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def atomic_activate(asset_base: Path, version_dir: Path) -> Path:
    active = asset_base / "active"
    temp = active.parent / (".tmp_" + version_dir.name)
    if temp.exists():
        shutil.rmtree(temp)
    shutil.copytree(version_dir, temp, dirs_exist_ok=True)
    target = active / version_dir.name
    if target.exists():
        shutil.rmtree(target)
    os.replace(temp, target)
    current_link = active / "current"
    if current_link.exists() or current_link.is_symlink():
        current_link.unlink(missing_ok=True)
    try:
        current_link.symlink_to(target, target_is_directory=True)
    except Exception:
        pass
    return target
