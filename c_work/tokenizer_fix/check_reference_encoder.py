from pathlib import Path
import torch
from safetensors.torch import save_file
from moshi.server_conditioner import EncoderService

root = Path(__file__).resolve().parents[2]
config = root / "c_work/artifacts/moshirag.local.json"
weights = Path.home() / "models/moshika-rag-pytorch-bf16/model.safetensors"

assert config.is_file(), f"Configuration not found: {config}"
assert weights.is_file(), f"Model weights not found: {weights}"
assert torch.cuda.is_available(), "No GPU available; run through sbatch"

print("GPU:", torch.cuda.get_device_name(0), flush=True)
print("Loading reference encoder...", flush=True)

with torch.inference_mode():
    service = EncoderService(
        config=str(config),
        moshi_weight=str(weights),
        conditioner="reference_with_time",
        device="cuda:0",
    )
    service.condition_provider.eval()

    text = "Apollo 11 launched on July 16, 1969."
    print("Test reference:", text, flush=True)
    tensor = service.encode(text)

    assert isinstance(tensor, torch.Tensor), "Output is not a tensor"
    assert tensor.ndim == 3, f"Unexpected output shape: {tensor.shape}"
    assert tensor.shape[0] == 1 and tensor.shape[1] > 0
    assert tensor.shape[2] == 4096, f"Unexpected output dimension: {tensor.shape}"
    assert torch.isfinite(tensor).all().item(), "Output contains nonfinite values"

    output = root / "c_work/artifacts/reference_smoke.safetensors"
    save_file({"tensor": tensor.detach().cpu().contiguous()}, str(output))

print("Output shape:", tuple(tensor.shape), flush=True)
print("Saved to:", output, flush=True)
print("REFERENCE ENCODER PASSED", flush=True)
