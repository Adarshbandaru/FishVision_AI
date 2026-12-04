import json
import random
from pathlib import Path
from io import BytesIO
from typing import Optional
from collections import Counter

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError

from .config import CONFIG, DEVICE, HF_TOKEN, HF_REPO_ID, ROOT
from .model_service import predict_one, get_classes, get_models_availability
from .cv_service import get_cv_status, detect_fish_roi, segment_fish_mask, extract_primary_crop

app = FastAPI(
    title="FishVision V2.2 API",
    version="2.2.0",
    description="200-class FishVision India 200 fish species recognition using six fine-tuned models with Stitch-inspired UI."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = ROOT / "data"

# V2.2 Canonical Metadata & Sample Paths
SPECIES_META_PATH = DATA_DIR / "india200_species_metadata.json"
VERIFIED_METRICS_PATH = DATA_DIR / "india200_verified_metrics.json"

SAMPLE_DATA_ROOT = ROOT / "sample-data"
SAMPLE_DATA_IMAGES = SAMPLE_DATA_ROOT / "images"
SAMPLE_DATA_MANIFEST = SAMPLE_DATA_ROOT / "manifest.json"

SAMPLES_DIR = SAMPLE_DATA_IMAGES
SAMPLE_MANIFEST_PATH = SAMPLE_DATA_MANIFEST

_species_cache = None
_metrics_cache = None
_sample_manifest_cache = None

def load_species_metadata():
    global _species_cache
    if _species_cache is None:
        if SPECIES_META_PATH.exists():
            _species_cache = json.loads(SPECIES_META_PATH.read_text(encoding="utf-8"))
        else:
            _species_cache = {}
    return _species_cache

def load_verified_metrics():
    global _metrics_cache
    if _metrics_cache is None:
        if VERIFIED_METRICS_PATH.exists():
            _metrics_cache = json.loads(VERIFIED_METRICS_PATH.read_text(encoding="utf-8"))
        else:
            _metrics_cache = {}
    return _metrics_cache

def load_sample_manifest():
    global _sample_manifest_cache
    if _sample_manifest_cache is None:
        if SAMPLE_MANIFEST_PATH.exists():
            data = json.loads(SAMPLE_MANIFEST_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "samples" in data:
                _sample_manifest_cache = data["samples"]
            elif isinstance(data, list):
                _sample_manifest_cache = data
            else:
                _sample_manifest_cache = []
        else:
            _sample_manifest_cache = []
    return _sample_manifest_cache


# ---------------------------------------------------------------------------
# CORE MODEL & SYSTEM ENDPOINTS
# ---------------------------------------------------------------------------

@app.get("/health")
@app.get("/api/health")
def health():
    avail = get_models_availability()
    all_avail = all(m["available"] for m in avail)
    return {
        "status": "ok",
        "device": DEVICE,
        "repo_id": HF_REPO_ID,
        "hf_token_configured": bool(HF_TOKEN),
        "models": len(CONFIG.get("models", [])),
        "cv_support": True,
        "version": "V2.2",
        "dataset": "FishVision India 200",
        "num_classes": CONFIG.get("num_classes", 200),
        "checkpoints_available": all_avail,
        "models_status": {m["name"]: m["status"] for m in avail}
    }

@app.get("/models")
@app.get("/api/models")
def models():
    return {"models": get_models_availability()}

@app.get("/classes")
@app.get("/api/classes")
def classes():
    try:
        cls_list = get_classes()
        return {"count": len(cls_list), "classes": cls_list}
    except Exception as e:
        raise HTTPException(503, str(e))

@app.get("/dataset/summary")
@app.get("/api/dataset/summary")
def dataset_summary():
    """Returns dataset statistics for FishVision India 200 V2.2."""
    avail = get_models_availability()
    all_avail = all(m["available"] for m in avail)
    return {
        "name": CONFIG.get("dataset", "FishVision India 200"),
        "version": CONFIG.get("version", "V2.2"),
        "num_classes": CONFIG.get("num_classes", 200),
        "checkpoints_available": all_avail,
        "checkpoints_note": CONFIG.get("checkpoints_note", ""),
        "models_count": len(CONFIG.get("models", [])),
        "models_status": {m["name"]: m["status"] for m in avail}
    }

@app.post("/predict")
@app.post("/api/predict")
async def predict(file: UploadFile = File(...), model: Optional[str] = Query(None)):
    if file.content_type not in ("image/jpeg", "image/png", "image/webp", "image/bmp"):
        raise HTTPException(400, "Upload a JPG, PNG, WEBP or BMP image.")
    data = await file.read()
    if len(data) > 15 * 1024 * 1024:
        raise HTTPException(413, "Image must be 15 MB or smaller.")
    try:
        image = Image.open(BytesIO(data)).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise HTTPException(400, "The uploaded file is not a valid image.")
    try:
        target_specs = CONFIG["models"]
        if model:
            target_specs = [
                m for m in CONFIG["models"]
                if model.lower() in (m["key"].lower(), m["name"].lower(), m.get("slug", "").lower())
            ]
            if not target_specs:
                raise HTTPException(404, f"Model '{model}' not found in registry.")

        results = []
        for spec in target_specs:
            try:
                results.append(predict_one(image, spec, top_k=5))
            except RuntimeError as e:
                if "V2.2 checkpoint not found" in str(e):
                    raise HTTPException(503, "V2.2 checkpoints not available. Upload 200-class checkpoint files to the checkpoints/ directory.")
                raise

        # Determine agreement and consensus — BUG-02 fix: deterministic tie-breaking
        predictions = [r["prediction"] for r in results]
        counts = Counter(predictions)
        max_count = max(counts.values())
        tied = sorted([k for k, v in counts.items() if v == max_count])
        most_common = tied[0]  # alphabetical tie-break = deterministic

        agreement_count = predictions.count(most_common)
        agreeing_models = [r["model"] for r in results if r["prediction"] == most_common]
        disagreeing_models = [
            {"model": r["model"], "predicted": r["prediction"], "confidence": r["confidence"]}
            for r in results if r["prediction"] != most_common
        ]
        total_latency = sum(r.get("latency_ms", 0.0) for r in results)

        return {
            "results": results,
            "best_model": "DINOv2",
            "consensus": {
                "species": most_common,
                "agreement_count": agreement_count,
                "total_models": len(results),
                "is_unanimous": agreement_count == len(results),
                "has_disagreement": agreement_count < len(results),
                "agreeing_models": agreeing_models,
                "disagreeing_models": disagreeing_models,
                "agreement_percentage": round((agreement_count / len(results)) * 100, 1)
            },
            "total_latency_ms": round(total_latency, 1),
            "note": "Live predictions are from the uploaded image. Frozen test metrics are separate."
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Inference failed: {type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
# SPECIES METADATA & BENCHMARKS ENDPOINTS
# ---------------------------------------------------------------------------

@app.get("/species")
@app.get("/api/species")
def get_all_species():
    """Returns metadata for all 200 fish species."""
    meta = load_species_metadata()
    return {"count": len(meta), "species": meta}

@app.get("/species/{species_name}")
@app.get("/api/species/{species_name}")
def get_single_species(species_name: str):
    """Returns metadata for a specific species by class name."""
    meta = load_species_metadata()
    # Direct lookup or case-insensitive search
    if species_name in meta:
        return meta[species_name]
    for k, v in meta.items():
        if k.lower() == species_name.lower():
            return v
    raise HTTPException(404, f"Species '{species_name}' not found in metadata catalog.")

@app.get("/benchmarks")
@app.get("/benchmark")
@app.get("/api/benchmarks")
@app.get("/api/benchmark")
def get_benchmarks():
    """Returns verified evaluation metrics across the 6 models."""
    return load_verified_metrics()


# ---------------------------------------------------------------------------
# AUTHENTIC SAMPLE GALLERY & DATASET EXPLORATION ENDPOINTS
# ---------------------------------------------------------------------------

@app.get("/samples/manifest")
@app.get("/samples/gallery")
@app.get("/api/samples/manifest")
@app.get("/api/samples/gallery")
def get_samples_manifest():
    """Returns the full manifest of genuine 200-class sample specimens."""
    samples = load_sample_manifest()
    return {"total": len(samples), "samples": samples}

@app.get("/samples/random")
@app.get("/api/samples/random")
def get_random_sample(species: Optional[str] = Query(None, description="Optional class_name filter")):
    """Returns a random authentic specimen, optionally filtered by species."""
    samples = load_sample_manifest()
    if not samples:
        raise HTTPException(404, "No sample specimens available.")
    if species:
        matching = [
            s for s in samples
            if s.get("class_name", "").lower() == species.lower()
            or s.get("scientific_name", "").lower() == species.lower()
        ]
        if not matching:
            raise HTTPException(404, f"No samples found for species '{species}'.")
        chosen = random.choice(matching)
    else:
        chosen = random.choice(samples)
    return chosen

@app.get("/samples/image/{filename}")
@app.get("/api/samples/image/{filename}")
def get_sample_image(filename: str):
    """Serves the authentic sample image file directly."""
    # Prevent directory traversal
    clean_filename = Path(filename).name
    image_path = SAMPLE_DATA_IMAGES / clean_filename
    if not image_path.exists():
        raise HTTPException(404, f"Sample image '{clean_filename}' not found.")
    return FileResponse(image_path, media_type="image/jpeg")


# ---------------------------------------------------------------------------
# COMPUTER VISION MODULES (YOLO / SAM / ROI EXTRACTION)
# ---------------------------------------------------------------------------

@app.get("/cv/status")
@app.get("/api/cv/status")
def cv_status():
    """Returns status of detection and segmentation modules."""
    return get_cv_status()

@app.post("/cv/detect")
@app.post("/api/cv/detect")
async def cv_detect(file: UploadFile = File(...)):
    """Detects fish specimen bounding boxes in the uploaded image."""
    data = await file.read()
    try:
        image = Image.open(BytesIO(data)).convert("RGB")
    except Exception:
        raise HTTPException(400, "Invalid image format.")
    detections = detect_fish_roi(image)
    return {"detections": detections, "count": len(detections)}

@app.post("/cv/segment")
@app.post("/api/cv/segment")
async def cv_segment(file: UploadFile = File(...)):
    """Computes contour segmentation mask for the specimen."""
    data = await file.read()
    try:
        image = Image.open(BytesIO(data)).convert("RGB")
    except Exception:
        raise HTTPException(400, "Invalid image format.")
    result = segment_fish_mask(image)
    return result

@app.post("/cv/analyze-combined")
@app.post("/api/cv/analyze-combined")
async def cv_analyze_combined(file: UploadFile = File(...)):
    """
    Combined Pipeline:
    1. Detects fish ROI
    2. Crops to bounding box
    3. Runs 6-Model Ensemble Inference on cropped region
    """
    data = await file.read()
    if len(data) > 15 * 1024 * 1024:
        raise HTTPException(413, "Image must be 15 MB or smaller.")
    try:
        image = Image.open(BytesIO(data)).convert("RGB")
    except Exception:
        raise HTTPException(400, "Invalid image format.")

    # 1. Detection
    detections = detect_fish_roi(image)
    primary_box = detections[0]["box_2d"]
    crop = extract_primary_crop(image, primary_box)

    # 2. Multi-model classification on crop
    results = []
    for spec in CONFIG["models"]:
        try:
            results.append(predict_one(crop, spec, top_k=5))
        except RuntimeError as e:
            if "V2.2 checkpoint not found" in str(e):
                raise HTTPException(503, "V2.2 checkpoints not available. Upload 200-class checkpoint files to the checkpoints/ directory.")
            raise

    predictions = [r["prediction"] for r in results]
    counts = Counter(predictions)
    max_count = max(counts.values())
    tied = sorted([k for k, v in counts.items() if v == max_count])
    most_common = tied[0]  # alphabetical tie-break = deterministic
    agreement_count = predictions.count(most_common)

    return {
        "detection": detections[0],
        "results": results,
        "best_model": "DINOv2",
        "consensus": {
            "species": most_common,
            "agreement_count": agreement_count,
            "total_models": len(results),
            "is_unanimous": agreement_count == len(results),
            "has_disagreement": agreement_count < len(results)
        },
        "pipeline": "ROI Extraction -> 6-Model Ensemble Inference"
    }
