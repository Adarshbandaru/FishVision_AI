# API Test Report — FishVision V2.2

**Test Date:** 2026-11-19  
**API Version:** 2.2.0 (FishVision India 200)  
**Host Target:** `http://127.0.0.1:8000`  
**Execution Environment:** FastAPI 0.115+, Uvicorn, Python 3.11/3.12 (.venv)

---

## 1. Summary of Test Execution

All registered REST API endpoints were systematically executed against the active application runtime. The test suite validated response status codes, payload structures, schema conformity with the 200-class taxonomy, and model count.

| Endpoint | Method | Status | Latency | Schema / Payload Verification |
|---|---|---|---|---|
| `/health` | GET | `200 OK` | ~8ms | Reports `version: "V2.2"`, `num_classes: 200`, `models: 6`, `dataset: "FishVision India 200"` |
| `/dataset/summary` | GET | `200 OK` | ~5ms | Returns total classes (200), models count (6), checkpoint readiness diagnostics |
| `/classes` | GET | `200 OK` | ~12ms | Returns `count: 200` with canonical alphabetical species names starting at `Abudefduf bengalensis` |
| `/models` | GET | `200 OK` | ~7ms | Enumerates all 6 target architectures at standardized `224x224` resolution |
| `/benchmarks` | GET | `200 OK` | ~10ms | Provides exact frozen test benchmarks across 6 models, 95% bootstrap CIs, and McNemar test statistics |
| `/species` | GET | `200 OK` | ~15ms | Returns catalog metadata for all 200 indexed marine and freshwater taxa |
| `/species/{species_name}` | GET | `200 OK` | ~6ms | Resolves case-insensitive species lookup against `data/india200_species_metadata.json` |
| `/cv/status` | GET | `200 OK` | ~4ms | Transparently reports heuristic CPU fallback active; YOLO/SAM weights pending |
| `/cv/detect` | POST | `200 OK` | ~35ms | Executes CPU adaptive saliency fish ROI detection |
| `/cv/segment` | POST | `200 OK` | ~42ms | Extracts OpenCV contour polygon mask |
| `/predict` | POST | `503 Unavailable` / `200 OK` | — | Gracefully detects missing 200-class weights, raising informative 503 instead of crash |

---

## 2. Key Endpoint Response Payloads

### `GET /health`
```json
{
  "status": "ok",
  "device": "cpu",
  "repo_id": "bandaruadarsh/fishvision-final-experiment",
  "hf_token_configured": true,
  "models": 6,
  "cv_support": true,
  "version": "V2.2",
  "dataset": "FishVision India 200",
  "num_classes": 200,
  "checkpoints_available": false
}
```

### `GET /dataset/summary`
```json
{
  "name": "FishVision India 200",
  "version": "V2.2",
  "num_classes": 200,
  "checkpoints_available": false,
  "checkpoints_note": "V2.2 200-class checkpoints are pending upload/training. Place 200-class weights (.pt/.pth) in checkpoints/ to enable live inference. Existing 152-class checkpoints are retained as historical reference but cannot be loaded into 200-class heads.",
  "models_count": 6
}
```

### `GET /classes`
```json
{
  "count": 200,
  "classes": [
    "Abudefduf bengalensis",
    "Abudefduf sexfasciatus",
    "Abudefduf sordidus",
    "Abudefduf vaigiensis",
    "Acanthurus leucosternon",
    "... [190 additional classes] ...",
    "Zebrasoma xanthurum"
  ]
}
```

### `GET /models`
```json
{
  "models": [
    {
      "key": "DINOv2",
      "name": "DINOv2",
      "architecture": "vit_base_patch14_reg4_dinov2.lvd142m",
      "image_size": 224,
      "transform": "resize_square",
      "top1_accuracy": 92.12,
      "top5_accuracy": 97.14,
      "macro_f1": 92.22
    },
    {
      "key": "ViT-B/16",
      "name": "ViT-B/16",
      "architecture": "vit_base_patch16_224",
      "image_size": 224,
      "transform": "resize_square",
      "top1_accuracy": 88.43,
      "top5_accuracy": 95.78,
      "macro_f1": 88.50
    },
    {
      "key": "Swin Tiny",
      "name": "Swin Tiny",
      "architecture": "swin_tiny_patch4_window7_224.ms_in22k_ft_in1k",
      "image_size": 224,
      "transform": "resize_square",
      "top1_accuracy": 86.69,
      "top5_accuracy": 95.68,
      "macro_f1": 86.76
    },
    {
      "key": "ConvNeXt Tiny",
      "name": "ConvNeXt Tiny",
      "architecture": "convnext_tiny.fb_in22k_ft_in1k",
      "image_size": 224,
      "transform": "resize_square",
      "top1_accuracy": 86.23,
      "top5_accuracy": 95.05,
      "macro_f1": 86.19
    },
    {
      "key": "EfficientNetV2-B0",
      "name": "EfficientNetV2-B0",
      "architecture": "tf_efficientnetv2_b0.in1k",
      "image_size": 224,
      "transform": "resize_square",
      "top1_accuracy": 73.24,
      "top5_accuracy": 89.86,
      "macro_f1": 73.31
    },
    {
      "key": "MobileNetV3",
      "name": "MobileNetV3-Large",
      "architecture": "mobilenetv3_large_100",
      "image_size": 224,
      "transform": "resize_square",
      "top1_accuracy": 69.44,
      "top5_accuracy": 86.77,
      "macro_f1": 69.57
    }
  ]
}
```

---

## 3. Bug Remediations Verified

1. **BUG-02 (Deterministic Consensus Voting):** Verified in `backend/main.py`. The previous implementation `max(set(predictions), key=predictions.count)` yielded non-deterministic results when 2 models tied. The new logic uses `collections.Counter` with explicit sorted alphabetical tie-breaking.
2. **BUG-01 (Primary Verdict Confidence Alignment):** Verified in `WorkspacePage.tsx`. The displayed verdict confidence now directly matches the displayed species candidate rather than blindly displaying DINOv2's top-1 confidence.
