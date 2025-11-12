import os

from .deps import get_redis, get_settings
from .sdxl import get_sdxl
from .triposr import run_triposr
from .utils_fs import atomic_activate, ensure_asset_dirs, new_version_dir, write_json

LOCK_TTL = 120


class LockError(Exception):
    pass


def acquire_lock(asset_id: str) -> str:
    redis_client = get_redis()
    token = os.urandom(8).hex()
    ok = redis_client.set(f"lock:{asset_id}", token, nx=True, ex=LOCK_TTL)
    if not ok:
        raise LockError("Asset is currently being edited by another user")
    return token


def release_lock(asset_id: str, token: str) -> None:
    redis_client = get_redis()
    key = f"lock:{asset_id}"
    if redis_client.get(key) == token:
        redis_client.delete(key)


def run_turn(
    asset_id: str,
    prompt: str,
    negative_prompt: str,
    seed,
    steps,
    cfg,
    resolution,
    collab_note=None,
    high_fidelity: bool = False,
):
    settings = get_settings()
    base = ensure_asset_dirs(settings.ASSETS_ROOT, asset_id)

    image = get_sdxl().generate(
        prompt,
        negative_prompt,
        seed=seed,
        steps=steps,
        cfg=cfg,
        resolution=resolution,
    )

    version_dir = new_version_dir(settings.ASSETS_ROOT, asset_id)
    image_path = version_dir / "image.png"
    image.save(image_path)
    metadata = {
        "prompt": prompt,
        "negative": negative_prompt,
        "seed": seed,
        "steps": steps,
        "cfg": cfg,
        "resolution": resolution,
        "collab_note": collab_note,
        "high_fidelity": high_fidelity,
    }
    write_json(version_dir / "prompt.json", metadata)

    mesh_path, texture_path = run_triposr(str(image_path), version_dir)

    active_version = atomic_activate(base, version_dir)

    return {
        "version_path": str(version_dir),
        "active_path": str(active_version),
        "image_path": str(image_path),
        "mesh_path": str(mesh_path),
        "texture_path": str(texture_path) if texture_path else "",
        "seed": seed,
    }
