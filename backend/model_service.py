from pathlib import Path
import os
import gc, json, threading
import torch
import timm
from PIL import Image
from torchvision import transforms
from huggingface_hub import hf_hub_download
from .config import CONFIG, HF_TOKEN, HF_REPO_ID, DEVICE, ROOT

torch.set_num_threads(max(1, min(4, os.cpu_count() or 2)))
MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)
_lock = threading.Lock()
_classes = None
_model_cache = {}  # Caches loaded models in RAM with smart bounded eviction

def get_classes():
    global _classes
    if _classes is not None:
        return _classes
    candidates = CONFIG.get("class_mapping_candidates", [
        "data/india200_class_mapping.json",
        "checkpoints/dinov2/class_mapping.json",
        "data/class_mapping.json"
    ])
    for remote in candidates:
        try:
            local_candidate = ROOT / remote
            if local_candidate.exists():
                data = json.loads(local_candidate.read_text(encoding="utf-8"))
            else:
                path = hf_hub_download(repo_id=HF_REPO_ID, filename=remote,
                                       repo_type="model", token=HF_TOKEN or None)
                data = json.loads(Path(path).read_text(encoding="utf-8"))
            if "idx_to_class" in data:
                names = data["idx_to_class"]
                if isinstance(names, dict):
                    names = [names[str(i)] for i in range(200)]
                _classes = list(names)
                break
            if "class_to_idx" in data:
                mapping = data["class_to_idx"]
                _classes = [k for k, v in sorted(mapping.items(), key=lambda x: x[1])]
                break
            if isinstance(data, dict) and all(isinstance(v, int) for v in data.values()):
                _classes = [k for k, v in sorted(data.items(), key=lambda x: x[1])]
                break
        except Exception:
            pass
    if _classes is None:
        for candidate_ckpt in [
            ROOT / "checkpoints/dinov2/best_dinov2_india200.pt",
            ROOT / "checkpoints/best_dinov2_india200.pt"
        ]:
            if candidate_ckpt.exists():
                raw = torch.load(candidate_ckpt, map_location="cpu", weights_only=False)
                if isinstance(raw, dict) and isinstance(raw.get("class_to_idx"), dict):
                    _classes = [k for k, v in sorted(raw["class_to_idx"].items(), key=lambda x: x[1])]
                    break
    if not _classes or len(_classes) != 200:
        raise RuntimeError(
            "Could not recover the 200-class canonical mapping. "
            "Ensure data/india200_class_mapping.json exists or is available in the checkpoints directory."
        )
    return _classes

def _get_tta_batches(image: Image.Image, spec: dict):
    """Generates both Full-Square Resize and Aspect-Preserving CenterCrop views."""
    size = spec.get("image_size", 224)
    tf_square = transforms.Compose([
        transforms.Resize((size, size)),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD)
    ])
    # All V2.2 models use 224x224: combine full-fish square view + center-crop view
    tf_crop = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(size),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD)
    ])
    return torch.stack([tf_square(image), tf_crop(image)], dim=0)

def _state_dict(raw):
    if isinstance(raw, dict):
        for key in ("model", "model_state_dict", "state_dict", "model_state", "net"):
            if key in raw and isinstance(raw[key], dict):
                raw = raw[key]
                break
    if not isinstance(raw, dict):
        raise RuntimeError("Unsupported checkpoint format.")
    cleaned = {}
    for key, value in raw.items():
        while key.startswith("module."):
            key = key[len("module."):]
        if torch.is_tensor(value):
            cleaned[key] = value
    if not cleaned:
        raise RuntimeError("No tensor weights found in checkpoint.")
    return cleaned

def _resolve_checkpoint_path(spec: dict) -> Path:
    local_path = ROOT / spec["filename"]
    if local_path.exists():
        return local_path
    
    fname = Path(spec["filename"]).name
    slug = spec.get("slug", "")
    alt_paths = [
        ROOT / "checkpoints" / slug / fname,
        ROOT / "checkpoints" / fname
    ]
    for ap in alt_paths:
        if ap.exists():
            return ap
            
    # Try Hugging Face download
    try:
        remote_file = f"experiments/V2.2/{slug.upper()}/{fname}"
        path = hf_hub_download(repo_id=HF_REPO_ID, filename=remote_file,
                               repo_type="model", token=HF_TOKEN or None)
        return Path(path)
    except Exception:
        raise RuntimeError(
            f"V2.2 checkpoint not found at {local_path}. "
            f"Place the 200-class checkpoint for {spec['name']} in checkpoints/{slug}/. "
            f"The existing 152-class checkpoints cannot be used for 200-class inference."
        )

def _load_model(spec):
    key = spec["key"]
    if key in _model_cache:
        return _model_cache[key]

    # Keep memory footprint bounded: retain champion DINOv2 plus at most one other model
    if len(_model_cache) >= 2:
        evict_keys = [k for k in list(_model_cache.keys()) if k != "DINOv2"]
        for ek in evict_keys:
            del _model_cache[ek]
        gc.collect()

    ckpt_path = _resolve_checkpoint_path(spec)

    kwargs = {"pretrained": False, "num_classes": CONFIG.get("num_classes", 200)}
    # DINOv2 requires explicit img_size=224 because its default in timm is 518
    if "dinov2" in spec["architecture"].lower():
        kwargs["img_size"] = spec.get("image_size", 224)

    model = timm.create_model(spec["architecture"], **kwargs)
    raw = torch.load(str(ckpt_path), map_location="cpu", weights_only=False)
    state = _state_dict(raw)
    model.load_state_dict(state, strict=True)
    model.eval()
    _model_cache[key] = model
    return model

def predict_one(image: Image.Image, spec: dict, top_k=5):
    import time
    t0 = time.perf_counter()
    classes = get_classes()
    with _lock:
        model = _load_model(spec)
        x = _get_tta_batches(image.convert("RGB"), spec)
        with torch.inference_mode():
            logits = model(x)
            probs = torch.softmax(logits, dim=1).mean(dim=0)
        k = min(top_k, len(classes))
        values, indices = torch.topk(probs, k=k)
        top = [{"species": classes[int(i)], "confidence": round(float(v)*100, 4)}
               for v, i in zip(values, indices)]
        t1 = time.perf_counter()
        return {"model": spec["name"], "prediction": top[0]["species"],
                "confidence": top[0]["confidence"], "top5": top,
                "latency_ms": round((t1 - t0) * 1000, 1)}

def get_models_availability():
    """Returns real-time availability and loaded status for all configured models."""
    status_list = []
    for spec in CONFIG.get("models", []):
        try:
            p = _resolve_checkpoint_path(spec)
            exists = p.exists()
            size_mb = round(p.stat().st_size / (1024 * 1024), 2) if exists else 0
        except Exception:
            exists = False
            size_mb = 0
            
        status_list.append({
            "key": spec["key"],
            "name": spec["name"],
            "architecture": spec["architecture"],
            "image_size": spec.get("image_size", 224),
            "top1_accuracy": spec.get("top1_accuracy", 0.0),
            "top5_accuracy": spec.get("top5_accuracy", 0.0),
            "macro_f1": spec.get("macro_f1", 0.0),
            "available": exists,
            "status": "loaded" if spec["key"] in _model_cache else ("available" if exists else "missing"),
            "size_mb": size_mb
        })
    return status_list
