# FishVision V2.2 Migration Audit

**Date:** 2026-11-19  
**Migration:** FishVision V2 (152-class) → FishVision V2.2 (200-class, FishVision India 200)  
**Git baseline commit:** faa0d3b — "Pre-migration checkpoint: existing 152-class implementation + audit_extraction"

---

## 1. Summary of Old System References

The following hardcoded values from the 152-class system must be replaced. All occurrences were verified by code inspection.

| Old Value | New Value | Context |
|---|---|---|
| 152 | 200 | Number of species/classes |
| 22,741 / 22741 | 39,932 / 39932 | Total dataset images |
| 15,305 / 15305 | 27,786 / 27786 | Training images |
| 4,127 / 4127 | 5,964 / 5964 | Validation images |
| 3,309 / 3309 | 6,182 / 6182 | Test images |
| 93.90% | 92.12% | Best model (DINOv2) Top-1 accuracy |
| 518×518 | 224×224 | DINOv2 input resolution (V2.2 uses 224×224 for all) |
| 5 models | 6 models | Model count (adds EfficientNetV2-B0) |
| "V2" / "v2.0" | "V2.2" | Version string |

---

## 2. Files With Old 152-class References

### Backend Files

#### `backend/main.py` (lines 1–280)
- Line 19: `description="152-class fish species recognition"` → update to 200
- Line 83: `GET /models` — no hardcoded count but driven by CONFIG
- Line 148: docstring `"Returns metadata for all 152 fish species."` → 200
- Lines 112–114: **BUG-02** — non-deterministic `max(set(predictions), key=predictions.count)` tie-breaking
- Line 177: docstring `"genuine 152-class sample specimens"` → 200
- Line 265: comment `"5-Model Ensemble Inference"` → 6-Model
- Line 280: comment `"5-Model Ensemble Inference"` → 6-Model

#### `backend/model_service.py` (lines 1–138)
- Line 34: `[names[str(i)] for i in range(152)]` — hardcoded 152 → 200
- Line 44: `cfg = next(x for x in CONFIG["models"] if x["key"] == "ViT-B/16")` — no key change but ViT key remains same
- Line 54: `if not _classes or len(_classes) != 152:` → 200
- Line 55–58: Error message references 152 → update
- Line 112: `kwargs["img_size"] = 518` for DINOv2 — REMOVE (all models 224×224 in V2.2)
- Line 110: `CONFIG["num_classes"]` — driven by config, OK after config update

#### `backend/config.py` (11 lines)
- Entire file: minimal, only reads model_config.json — update to add V2.2 constants

#### `models/model_config.json`
- Line 4: `"num_classes": 152` → 200
- Lines 10–45: 5 model entries with 152-class checkpoint filenames → replace with 6 V2.2 entries
- Line 11: DINOv2 `"image_size": 518` → 224
- Lines 48–50: `class_mapping_candidates` → update to india200 mapping

### Data Files

#### `data/class_mapping.json` — 152-class mapping (keep for backward compat, do not delete)
#### `data/verified_metrics.json` — 5-model 152-class metrics (keep, do not delete)
#### `data/species_metadata.json` — 152-species ecological data (keep, do not delete)

**New files to create:**
- `data/india200_class_mapping.json` — 200-class V2.2 authoritative mapping
- `data/india200_verified_metrics.json` — 6-model V2.2 official metrics
- `data/india200_split_counts.json` — 200×{test,train,val,total} from v2_2_split_class_counts.csv

### Frontend Files

#### `frontend/src/pages/DashboardPage.tsx` (310 lines)
- Line 65: `"152 distinct marine & freshwater taxa"` → 200
- Line 58: `"SYS_VER: 2.4.9_PROD"` → V2.2.0_PROD
- Multiple: 5-model references → 6-model
- Hardcoded benchmark accuracy if any: 93.90% → 92.12%

#### `frontend/src/pages/WorkspacePage.tsx` (880 lines)
- **BUG-01:** Lines ~163–167, 560–575: Primary verdict card displays consensus species but DINOv2's confidence — fix to show matching species/confidence pair
- Any hardcoded "152" count references → 200
- "5-model" → "6-model"
- EfficientNetV2-B0 missing from any hardcoded model maps

#### `frontend/src/pages/BenchmarksPage.tsx`
- All 152-class benchmark numbers → V2.2 values
- 5 model rows → 6 model rows (add EfficientNetV2-B0)
- Dataset statistics → V2.2

#### `frontend/src/pages/MethodologyPage.tsx`
- DINOv2 resolution: 518×518 → 224×224
- Dataset: 152 → 200, 22741 → 39932, splits updated

#### `frontend/src/pages/CatalogPage.tsx`
- Species count references: 152 → 200

#### `frontend/src/pages/HistoryPage.tsx`
- Model count/list if hardcoded: add EfficientNetV2-B0

#### `frontend/src/types/index.ts` (141 lines)
- Any numeric literal `152` → 200
- EfficientNetV2-B0 added to model type/enum

#### `frontend/src/services/api.ts` (120 lines)
- Add `GET /dataset/summary` method

---

## 3. Bugs Being Fixed

| Bug ID | File | Issue | Fix |
|---|---|---|---|
| BUG-01 | WorkspacePage.tsx ~L163-167 | Primary verdict shows consensus species but DINOv2 confidence — mismatch when models disagree | Display confidence for the actually-displayed species |
| BUG-02 | main.py L112-114 | `max(set(predictions), key=predictions.count)` is non-deterministic on ties | Use Counter + sorted alphabetical tie-break |
| BUG-03 | tools/test_live_inference.py L22 | Test script multiplies already-percentage confidence × 100 | Fix multiplier (note: this file is not part of the production app) |

---

## 4. Features NOT Implemented (Document Only)

The following features are referenced in the UI but are not functionally implemented:
- **YOLO fish detection** (`cv/detect` endpoint): Uses CPU adaptive saliency as fallback, not actual YOLO
- **SAM segmentation** (`cv/segment` endpoint): Uses OpenCV contour masking, not actual SAM
- **Sample gallery** (`/samples/manifest` endpoint): Returns empty list unless `data/demo_samples/` is populated

These are documented but NOT operational — do NOT falsely claim they work.

---

## 5. Critical Blocker: V2.2 Checkpoints Missing

**Status: BLOCKER — Inference not possible until resolved.**

No V2.2 (200-class) model checkpoint files exist anywhere on the system. The expected checkpoint files are:

| Expected Filename | Architecture | Expected Size |
|---|---|---|
| `checkpoints/best_dinov2_india200.pt` | vit_base_patch14_reg4_dinov2.lvd142m | ~330 MB |
| `checkpoints/best_vitb16_india200.pt` | vit_base_patch16_224 | ~328 MB |
| `checkpoints/best_swin_tiny_india200.pt` | swin_tiny_patch4_window7_224.ms_in22k_ft_in1k | ~106 MB |
| `checkpoints/best_convnext_tiny_india200.pt` | convnext_tiny.fb_in22k_ft_in1k | ~107 MB |
| `checkpoints/best_efficientnetv2_b0_india200.pt` | tf_efficientnetv2_b0.in1k | ~25 MB |
| `checkpoints/best_mobilenetv3_large_india200.pt` | mobilenetv3_large_100 | ~17 MB |

**What exists (old 152-class, NOT compatible):**
- `checkpoints/DINOv2_MasterBest_152.pth` — 330.8 MB, 152-class output head
- `checkpoints/ViT_B16_V2_Best_152.pth` — 327.8 MB, 152-class output head
- `checkpoints/Swin_Tiny_Best_152.pth` — 105.5 MB, 152-class output head
- `checkpoints/ConvNeXt_Tiny_Best_152.pth` — 106.6 MB, 152-class output head
- `checkpoints/MobileNetV3_Best_152.pth` — 17.0 MB, 152-class output head

**These cannot be used for 200-class inference.** The classification head has shape `[152, feature_dim]`. Loading into a 200-class model will fail with a strict weight mismatch error.

**Action required:** Train models on FishVision India 200 V2.2 and place the resulting `.pt` files in `checkpoints/`.

---

## 6. What Was NOT Changed

- `data/class_mapping.json` — kept (152-class backward compat)
- `data/verified_metrics.json` — kept (152-class historical record)
- `data/species_metadata.json` — kept (152-species ecological data)
- `checkpoints/*.pth` — kept (not deleted; cannot be used for 200-class inference)
- `backend/cv_service.py` — no changes needed (preprocessing is resolution-agnostic)
- `frontend/src/App.tsx` — routing unchanged
- `frontend/src/components/` — UI components unchanged
- All `.bat` scripts — unchanged
- `vite.config.ts` — unchanged
- All tool scripts in `tools/` — unchanged (note BUG-03 documented but not in production path)
