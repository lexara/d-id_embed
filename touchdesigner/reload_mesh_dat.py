import os

# CONFIG - update these paths/op names in TouchDesigner to match your setup
ASSET_ACTIVE_DIR = r"C:/path/to/circular3d/assets/asset_0001/active"
GEO_COMP = op('geo1')
FILE_SOP = op('filein1')
PARTICLE_NODE = op('particles1')
IMAGE_TOP = op('image_in')

_last_dir = None
_last_mtime = 0


def _find_latest_version_dir():
    try:
        entries = [os.path.join(ASSET_ACTIVE_DIR, item) for item in os.listdir(ASSET_ACTIVE_DIR)]
        dirs = [path for path in entries if os.path.isdir(path) and os.path.basename(path).startswith('v_')]
        if not dirs:
            return None
        return max(dirs, key=lambda path: os.path.getmtime(path))
    except Exception:
        return None


def _first(path, pattern):
    for name in os.listdir(path):
        if name.lower().endswith(pattern):
            return os.path.join(path, name)
    return None


def tick():
    global _last_dir, _last_mtime
    version_dir = _find_latest_version_dir()
    if not version_dir:
        run('tick()', delayFrames=12)
        return
    mtime = os.path.getmtime(version_dir)
    if version_dir != _last_dir or mtime != _last_mtime:
        _last_dir, _last_mtime = version_dir, mtime
        mesh = _first(version_dir, '.obj')
        texture = None
        textures_dir = os.path.join(version_dir, 'textures')
        if os.path.isdir(textures_dir):
            for filename in os.listdir(textures_dir):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    texture = os.path.join(textures_dir, filename)
                    break
        if not texture:
            texture = _first(version_dir, '.png')
        if mesh and FILE_SOP:
            FILE_SOP.par.file = mesh
        if texture and IMAGE_TOP:
            IMAGE_TOP.par.file = texture
        if PARTICLE_NODE:
            try:
                PARTICLE_NODE.par.reseed.pulse()
            except Exception:
                pass
    run('tick()', delayFrames=6)


run('tick()', delayFrames=1)
