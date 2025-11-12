import os
from functools import lru_cache

import redis
import torch
from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self) -> None:
        self.REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        self.ASSETS_ROOT = os.path.abspath(os.getenv("ASSETS_ROOT", "../assets"))
        self.DEFAULT_ASSET_ID = os.getenv("DEFAULT_ASSET_ID", "asset_0001")
        self.SDXL_MODE = os.getenv("SDXL_MODE", "TURBO")
        self.SDXL_TURBO_ID = os.getenv("SDXL_TURBO_ID", "stabilityai/sdxl-turbo")
        self.SDXL_BASE_ID = os.getenv("SDXL_BASE_ID", "stabilityai/stable-diffusion-xl-base-1.0")
        self.LCM_LORA_ID = os.getenv("LCM_LORA_ID", "latent-consistency/lcm-lora-sdxl")
        self.TRIPOSR_CMD = os.getenv("TRIPOSR_CMD", "triposr")
        torch_dtype = os.getenv("TORCH_DTYPE", "fp16").lower()
        self.TORCH_DTYPE = torch.float16 if torch_dtype == "fp16" else torch.bfloat16


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


@lru_cache(maxsize=1)
def get_redis() -> redis.Redis:
    return redis.Redis.from_url(get_settings().REDIS_URL, decode_responses=True)
