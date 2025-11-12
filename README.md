# Circular3D Scaffold

This repository contains a minimal yet fully working scaffold that connects a text prompt to a real-time TouchDesigner experience via SDXL image generation and TripoSR mesh reconstruction.

## Features

- FastAPI backend with a `/turn` endpoint that orchestrates prompt → image → mesh → activation.
- SDXL Turbo or SDXL+LCM image generation with 4–6 inference steps for interactive latency.
- TripoSR integration to convert generated images into meshes.
- Atomic asset versioning with Redis locking and filesystem swaps.
- TouchDesigner helper script for hot-reloading the latest mesh and triggering particle effects.

## Repository Layout

```
circular3d/
  backend/
    app/
      __init__.py
      main.py
      deps.py
      schemas.py
      jobs.py
      sdxl.py
      triposr.py
      utils_fs.py
    requirements.txt
    .env.example
    run.py
  assets/
    asset_0001/
      versions/
      active/
  models/
  touchdesigner/
    reload_mesh_dat.py
  d-id_embed.html
  README.md
```

## Getting Started

1. **Install dependencies**

   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables**

   Copy `.env.example` to `.env` and adjust paths, model IDs, and TripoSR command as needed.

3. **Start services**

   - Launch Redis locally (e.g., `redis-server`).
   - Run the backend: `python run.py`.

4. **Trigger a generation turn**

   ```bash
   curl -X POST http://localhost:8000/turn \
     -H "Content-Type: application/json" \
     -d '{
       "asset_id": "asset_0001",
       "prompt": "a minimalist ceramic vase, soft matte glaze, studio lighting, 3/4 view",
       "negative_prompt": "distortion, text, watermark",
       "seed": 421337,
       "steps": 4,
       "cfg": 1.5,
       "resolution": "768"
     }'
   ```

5. **Integrate with TouchDesigner**

   Use the script at `touchdesigner/reload_mesh_dat.py` in a Text DAT to hot-reload meshes and trigger particle systems.

## Notes

- Ensure SDXL and TripoSR weights are cached to `models/` for optimal performance.
- The default configuration uses fp16 precision; adjust `TORCH_DTYPE` if your GPU prefers bfloat16.
- For production, consider adding endpoints for version listing and activation, as well as websocket notifications.
