import torch
from diffusers import AutoPipelineForText2Image, LCMScheduler

from .deps import get_settings


class SDXLGenerator:
    def __init__(self) -> None:
        settings = get_settings()
        dtype = settings.TORCH_DTYPE
        if settings.SDXL_MODE.upper() == "TURBO":
            self.pipe = AutoPipelineForText2Image.from_pretrained(
                settings.SDXL_TURBO_ID, torch_dtype=dtype, variant="fp16"
            ).to("cuda")
            self.pipe.enable_vae_tiling()
            self.pipe.enable_model_cpu_offload()
            self.mode = "TURBO"
        else:
            self.pipe = AutoPipelineForText2Image.from_pretrained(
                settings.SDXL_BASE_ID, torch_dtype=dtype
            ).to("cuda")
            self.pipe.scheduler = LCMScheduler.from_config(self.pipe.scheduler.config)
            self.pipe.load_lora_weights(settings.LCM_LORA_ID)
            self.pipe.fuse_lora()
            self.pipe.enable_vae_tiling()
            self.pipe.enable_model_cpu_offload()
            self.mode = "LCM"

    @torch.inference_mode()
    def generate(
        self,
        prompt: str,
        negative_prompt: str = "",
        seed=None,
        steps: int = 4,
        cfg: float = 1.5,
        resolution: str = "768",
    ):
        generator = torch.Generator(device="cuda")
        if seed is not None:
            generator = generator.manual_seed(int(seed))
        height = width = int(resolution)
        result = self.pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            num_inference_steps=int(steps),
            guidance_scale=float(cfg),
            height=height,
            width=width,
            generator=generator,
        )
        return result.images[0]


_sdxl_gen = None


def get_sdxl() -> SDXLGenerator:
    global _sdxl_gen
    if _sdxl_gen is None:
        _sdxl_gen = SDXLGenerator()
    return _sdxl_gen
