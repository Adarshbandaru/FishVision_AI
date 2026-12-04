"""
FishVision V2.2 — Automated Hugging Face Checkpoint Downloader & Validator
Authenticates via HF_TOKEN, discovers and downloads the best 200-class checkpoints
for all six architectures from bandaruadarsh/FishVision-V2-Backup, validates shapes,
and sets up local storage.
"""

import os
import sys
import json
import shutil
import hashlib
from pathlib import Path
from dotenv import load_dotenv
from huggingface_hub import HfApi, hf_hub_download
import torch
import timm

load_dotenv()

REPO_ID = os.getenv("HF_REPO_ID", "bandaruadarsh/FishVision-V2-Backup")
TOKEN = os.getenv("HF_TOKEN")

if not TOKEN:
    print("[ERROR] HF_TOKEN is not configured in the environment or .env file.")
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[1]
CHECKPOINTS_DIR = ROOT / "checkpoints"
CHECKPOINTS_DIR.mkdir(exist_ok=True)

MODELS = [
    {
        "key": "DINOv2",
        "name": "DINOv2",
        "slug": "dinov2",
        "architecture": "vit_base_patch14_reg4_dinov2.lvd142m",
        "hf_dir": "experiments/V2.2/DINOv2",
        "checkpoint_file": "best_dinov2_india200.pt",
        "image_size": 224,
    },
    {
        "key": "ViT-B/16",
        "name": "ViT-B/16",
        "slug": "vit_b16",
        "architecture": "vit_base_patch16_224",
        "hf_dir": "experiments/V2.2/ViT_B16",
        "checkpoint_file": "best_vitb16_india200.pt",
        "image_size": 224,
    },
    {
        "key": "Swin Tiny",
        "name": "Swin Tiny",
        "slug": "swin_tiny",
        "architecture": "swin_tiny_patch4_window7_224.ms_in22k_ft_in1k",
        "hf_dir": "experiments/V2.2/Swin_Tiny",
        "checkpoint_file": "best_swin_tiny_india200.pt",
        "image_size": 224,
    },
    {
        "key": "ConvNeXt Tiny",
        "name": "ConvNeXt Tiny",
        "slug": "convnext_tiny",
        "architecture": "convnext_tiny.fb_in22k_ft_in1k",
        "hf_dir": "experiments/V2.2/ConvNeXt_Tiny",
        "checkpoint_file": "best_convnext_tiny_india200.pt",
        "image_size": 224,
    },
    {
        "key": "EfficientNetV2-B0",
        "name": "EfficientNetV2-B0",
        "slug": "efficientnetv2_b0",
        "architecture": "tf_efficientnetv2_b0.in1k",
        "hf_dir": "experiments/V2.2/EfficientNetV2_B0",
        "checkpoint_file": "best_efficientnetv2_b0_india200.pt",
        "image_size": 224,
    },
    {
        "key": "MobileNetV3",
        "name": "MobileNetV3-Large",
        "slug": "mobilenetv3_large",
        "architecture": "mobilenetv3_large_100",
        "hf_dir": "experiments/V2.2/MobileNetV3_Large",
        "checkpoint_file": "best_mobilenetv3_large_india200.pt",
        "image_size": 224,
    },
]

EXTRA_FILES = [
    "class_mapping.json",
    "final_test_results.json",
    "training_history.csv"
]

def clean_state_dict(raw):
    if isinstance(raw, dict):
        for key in ("model", "model_state_dict", "state_dict", "model_state", "net"):
            if key in raw and isinstance(raw[key], dict):
                raw = raw[key]
                break
    cleaned = {}
    for key, value in raw.items():
        while key.startswith("module."):
            key = key[len("module."):]
        if torch.is_tensor(value):
            cleaned[key] = value
    return cleaned

def compute_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=" * 70, flush=True)
    print("FISHVISION V2.2 — CHECKPOINT RETRIEVAL & INTEGRATION PIPELINE", flush=True)
    print("=" * 70, flush=True)
    print(f"Hugging Face Repository: {REPO_ID}", flush=True)
    print(f"Target Checkpoints Root: {CHECKPOINTS_DIR}", flush=True)
    
    api = HfApi(token=TOKEN)
    repo_info = api.model_info(REPO_ID, files_metadata=True)
    remote_sizes = {s.rfilename: s.size for s in repo_info.siblings}
    
    results = []

    for m in MODELS:
        print(f"\n[{m['name']}] Initiating retrieval for {m['architecture']}...", flush=True)
        model_dir = CHECKPOINTS_DIR / m["slug"]
        model_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. Download metadata files
        for extra in EXTRA_FILES:
            hf_path = f"{m['hf_dir']}/{extra}"
            target_path = model_dir / extra
            if target_path.exists() and target_path.stat().st_size > 0:
                print(f"  Existing file: {extra} ({target_path.stat().st_size} bytes)", flush=True)
            else:
                print(f"  Downloading: {hf_path} -> {extra}...", flush=True)
                cached = hf_hub_download(repo_id=REPO_ID, filename=hf_path, token=TOKEN)
                shutil.copy2(cached, target_path)
                print(f"  Saved: {extra} ({target_path.stat().st_size} bytes)", flush=True)
        
        # 2. Download checkpoint
        ckpt_hf_path = f"{m['hf_dir']}/{m['checkpoint_file']}"
        expected_size = remote_sizes.get(ckpt_hf_path)
        ckpt_local = model_dir / m["checkpoint_file"]
        
        if ckpt_local.exists() and (expected_size is None or ckpt_local.stat().st_size == expected_size):
            print(f"  Existing valid checkpoint: {m['checkpoint_file']} ({ckpt_local.stat().st_size / (1024*1024):.1f} MB)", flush=True)
        else:
            print(f"  Downloading checkpoint from HF: {ckpt_hf_path} (Expected: {expected_size / (1024*1024):.1f} MB)...", flush=True)
            cached = hf_hub_download(repo_id=REPO_ID, filename=ckpt_hf_path, token=TOKEN)
            if ckpt_local.exists():
                ckpt_local.unlink()
            shutil.copy2(cached, ckpt_local)
            actual_size = ckpt_local.stat().st_size
            print(f"  Downloaded: {m['checkpoint_file']} ({actual_size / (1024*1024):.1f} MB)", flush=True)
            if expected_size and actual_size != expected_size:
                raise RuntimeError(f"Size mismatch for {ckpt_local}: got {actual_size}, expected {expected_size}")

        # Compute SHA256
        print("  Computing SHA256 checksum...", flush=True)
        sha256 = compute_sha256(ckpt_local)
        print(f"  SHA256: {sha256[:16]}...{sha256[-16:]}", flush=True)

        # 3. Verify class mapping
        mapping_file = model_dir / "class_mapping.json"
        mapping = json.loads(mapping_file.read_text(encoding="utf-8"))
        num_classes = len(mapping)
        print(f"  Class mapping verified: {num_classes} classes.", flush=True)
        if num_classes != 200:
            raise RuntimeError(f"Expected 200 classes in {mapping_file}, got {num_classes}")

        # 4. Instantiate model & load weights
        print(f"  Instantiating architecture: {m['architecture']} (num_classes=200)...", flush=True)
        create_kwargs = {"pretrained": False, "num_classes": 200}
        if "dinov2" in m["architecture"].lower():
            create_kwargs["img_size"] = m["image_size"]

        net = timm.create_model(m["architecture"], **create_kwargs)
        raw_state = torch.load(ckpt_local, map_location="cpu", weights_only=False)
        state = clean_state_dict(raw_state)
        
        load_result = net.load_state_dict(state, strict=True)
        print(f"  PyTorch state_dict loaded: {load_result}", flush=True)
        net.eval()

        # 5. Test forward pass with dummy tensor
        dummy = torch.randn(1, 3, m["image_size"], m["image_size"])
        with torch.no_grad():
            out = net(dummy)
        print(f"  Forward pass output shape: {list(out.shape)}", flush=True)
        if out.shape != (1, 200):
            raise RuntimeError(f"Unexpected output shape: {out.shape}, expected (1, 200)")

        # Record validation result
        results.append({
            "model": m["name"],
            "key": m["key"],
            "slug": m["slug"],
            "architecture": m["architecture"],
            "checkpoint_file": m["checkpoint_file"],
            "checkpoint_path": str(ckpt_local.relative_to(ROOT)).replace("\\", "/"),
            "size_bytes": ckpt_local.stat().st_size,
            "size_mb": round(ckpt_local.stat().st_size / (1024 * 1024), 2),
            "sha256": sha256,
            "classes": num_classes,
            "output_dim": out.shape[1],
            "status": "LOADED_AND_VERIFIED"
        })

    print("\n" + "=" * 70, flush=True)
    print("ALL SIX MODELS SUCCESSFULLY DOWNLOADED, LOADED, AND VERIFIED!", flush=True)
    print("=" * 70, flush=True)
    for r in results:
        print(f"  {r['model']:<18} | {r['architecture']:<45} | {r['size_mb']:>6.1f} MB | Status: {r['status']}", flush=True)

    out_summary = ROOT / "checkpoints" / "download_verification_summary.json"
    out_summary.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nSummary report saved to: {out_summary}", flush=True)

if __name__ == "__main__":
    main()
