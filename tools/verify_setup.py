"""
FishVision AI V2.2 — Environment & Checkpoint Verification Tool
Runs during FIRST_TIME_SETUP.bat and run.bat pre-flight checks.
"""
import sys
import os
import json
from pathlib import Path

# Bound thread allocation to prevent OpenBLAS memory errors
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

def verify_all():
    print("=" * 70)
    print("FISHVISION AI V2.2 — SYSTEM ENVIRONMENT & CHECKPOINT AUDIT")
    print("=" * 70)
    
    # 1. Python version check
    v = sys.version_info
    print(f"[1/5] Python Version: {v.major}.{v.minor}.{v.micro} ({'64-bit' if sys.maxsize > 2**32 else '32-bit'})")
    if v.major != 3 or v.minor < 10 or v.minor > 12:
        print(f"      WARNING: Python 3.10-3.12 is recommended. Current is {v.major}.{v.minor}.")
    else:
        print("      PASS: Compatible Python runtime.")

    # 2. PyTorch & Core Libraries
    print("\n[2/5] Testing Core ML Libraries...")
    try:
        import torch
        import torchvision
        import timm
        import fastapi
        import uvicorn
        from PIL import Image
        import pandas
        print(f"      PyTorch:     {torch.__version__} (CUDA available: {torch.cuda.is_available()})")
        print(f"      Torchvision: {torchvision.__version__}")
        print(f"      timm:        {timm.__version__}")
        print(f"      FastAPI:     {fastapi.__version__}")
        print("      PASS: All core libraries imported successfully.")
    except ImportError as e:
        print(f"      FAIL: Missing required dependency: {e}")
        return False

    # 3. Model Configuration & Checkpoints
    print("\n[3/5] Verifying 6 Model Checkpoints (FishVision India 200)...")
    cfg_path = ROOT / "models" / "model_config.json"
    if not cfg_path.exists():
        print(f"      FAIL: Configuration file missing: {cfg_path}")
        return False
        
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    ckpts_dir = ROOT / "checkpoints"
    ckpts_dir.mkdir(exist_ok=True)
    
    missing_models = []
    for spec in cfg["models"]:
        m_name = spec["name"]
        rel_fn = spec["filename"]
        local_file = ROOT / rel_fn
        
        # Fallback check
        if not local_file.exists():
            fname = Path(rel_fn).name
            slug = spec.get("slug", "")
            alt1 = ROOT / "checkpoints" / slug / fname
            alt2 = ROOT / "checkpoints" / fname
            if alt1.exists():
                local_file = alt1
            elif alt2.exists():
                local_file = alt2

        if local_file.exists():
            sz_mb = local_file.stat().st_size / (1024 * 1024)
            print(f"      PASS: {m_name:<18} -> {local_file.relative_to(ROOT)} ({sz_mb:.1f} MB)")
        else:
            print(f"      MISSING: {m_name:<18} -> {rel_fn}")
            missing_models.append(spec)
            
    if missing_models:
        print(f"\n      MISSING {len(missing_models)} checkpoint(s). Run 'python tools/download_all_checkpoints.py'")
        return False

    # 4. Canonical Class Mapping
    print("\n[4/5] Verifying Canonical 200-Class Mapping...")
    try:
        from backend.model_service import get_classes
        classes = get_classes()
        print(f"      PASS: Loaded {len(classes)} canonical classes.")
        if len(classes) != 200:
            print(f"      FAIL: Expected 200 classes, got {len(classes)}.")
            return False
    except Exception as e:
        print(f"      FAIL: Could not load canonical class mapping: {e}")
        return False

    # 5. Model Architecture Instantiation Check
    print("\n[5/5] Testing Architecture Construction in timm...")
    for spec in cfg["models"]:
        m_name = spec["name"]
        arch = spec["architecture"]
        try:
            kwargs = {"pretrained": False, "num_classes": cfg.get("num_classes", 200)}
            if "dinov2" in arch.lower():
                kwargs["img_size"] = spec.get("image_size", 224)
            test_m = timm.create_model(arch, **kwargs)
            print(f"      PASS: {m_name:<18} constructed successfully ({arch})")
            del test_m
        except Exception as e:
            print(f"      FAIL: Could not construct {m_name}: {e}")
            return False

    print("\n" + "=" * 70)
    print("ALL VERIFICATION CHECKS PASSED — FISHVISION V2.2 READY FOR INFERENCE")
    print("=" * 70)
    return True

if __name__ == "__main__":
    success = verify_all()
    sys.exit(0 if success else 1)
