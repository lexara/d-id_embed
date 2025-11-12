import subprocess
from pathlib import Path

from .deps import get_settings


def run_triposr(image_path: str, out_dir: Path):
    settings = get_settings()
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [settings.TRIPOSR_CMD, "-i", image_path, "-o", str(out_dir)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"TripoSR failed: {proc.stderr}\nCMD: {' '.join(cmd)}")
    mesh = out_dir / "mesh.obj"
    texture = out_dir / "albedo.png"
    if not mesh.exists():
        objs = list(out_dir.glob("*.obj"))
        if objs:
            mesh = objs[0]
    return mesh, texture if texture.exists() else None
