from pydantic import BaseModel, Field
from typing import Optional, Literal


class ImageRequest(BaseModel):
    prompt: str
    negative_prompt: str = ""
    seed: Optional[int] = None
    steps: int = 4
    cfg: float = 1.5
    resolution: Literal["512", "768", "1024"] = "768"
    style: Optional[str] = None
    strength_ref: float = 0.0


class MeshRequest(BaseModel):
    image_path: str
    asset_id: str


class TurnRequest(BaseModel):
    asset_id: str = Field(default="asset_0001")
    prompt: str
    negative_prompt: str = ""
    seed: Optional[int] = None
    steps: int = 4
    cfg: float = 1.5
    resolution: Literal["512", "768", "1024"] = "768"
    high_fidelity: bool = False
    collab_note: Optional[str] = None


class TurnResponse(BaseModel):
    version_path: str
    active_path: str
    image_path: str
    mesh_path: str
    texture_path: str
    seed: Optional[int]
