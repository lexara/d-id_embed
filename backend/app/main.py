from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .jobs import LockError, acquire_lock, release_lock, run_turn
from .schemas import TurnRequest, TurnResponse

app = FastAPI(title="Circular3D")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/turn", response_model=TurnResponse)
def turn(req: TurnRequest):
    token = None
    try:
        token = acquire_lock(req.asset_id)
    except LockError as exc:  # noqa: PERF203
        raise HTTPException(status_code=423, detail=str(exc)) from exc

    try:
        result = run_turn(
            asset_id=req.asset_id,
            prompt=req.prompt,
            negative_prompt=req.negative_prompt,
            seed=req.seed,
            steps=req.steps,
            cfg=req.cfg,
            resolution=req.resolution,
            collab_note=req.collab_note,
            high_fidelity=req.high_fidelity,
        )
        return JSONResponse(result)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    finally:
        if token:
            release_lock(req.asset_id, token)
