# Model and Data Inventory — FishVision V2.2 Migration

**Generated Date:** 2026-11-19  
**System Target:** FishVision India 200 (V2.2)  
**Workspace:** `c:\Users\adars\Downloads\FishVision_V2_App\FishVision_V2_App`

---

## 1. Executive Summary

A comprehensive file-level and filesystem audit was conducted across the workspace, the user's `Downloads` directory, HuggingFace local caches, and archive files.

Key findings:
1. **Existing Checkpoints:** Five 152-class checkpoints exist locally in `checkpoints/` (totaling ~888 MB).
2. **Target V2.2 Checkpoints:** No `.pt` or `.pth` weights for the 200-class models were found on disk or within downloaded archives. The V2.2 training records (`FishVision_V2_2_Experiment_Records.zip`) contain logs, CSVs, and metrics, but not binary model weights.
3. **Target V2.2 Datasets & Benchmark Metrics:** Authoritative 200-class mapping, 6-model test comparison metrics, bootstrap confidence intervals, McNemar test results, and per-class split counts were fully discovered in `C:\Users\adars\Downloads\FishVision_V2_2_FINAL_RESEARCH_PACKAGE\`.

---

## 2. Model Checkpoint Inventory

### A. Existing 152-Class Checkpoints (`checkpoints/`)

| File Name | Architecture | Classes | Input Size | Disk Size | Status |
|---|---|---:|---|---:|---|
| `DINOv2_MasterBest_152.pth` | `vit_base_patch14_reg4_dinov2.lvd142m` | 152 | 518×518 | 330.8 MB | Incompatible with 200-class inference (head dimension: 152) |
| `ViT_B16_V2_Best_152.pth` | `vit_base_patch16_224` | 152 | 224×224 | 327.8 MB | Incompatible with 200-class inference (head dimension: 152) |
| `Swin_Tiny_Best_152.pth` | `swin_tiny_patch4_window7_224` | 152 | 224×224 | 105.5 MB | Incompatible with 200-class inference (head dimension: 152) |
| `ConvNeXt_Tiny_Best_152.pth` | `convnext_tiny` | 152 | 224×224 | 106.6 MB | Incompatible with 200-class inference (head dimension: 152) |
| `MobileNetV3_Best_152.pth` | `mobilenetv3_large_100` | 152 | 224×224 | 17.0 MB | Incompatible with 200-class inference (head dimension: 152) |

> [!CAUTION]
> Attempting to load 152-class weights into 200-class classification heads triggers PyTorch dimension mismatch errors (`torch.nn.modules.module.ModuleAttributeError` / size mismatch for weight tensor `[200, D]` vs `[152, D]`). The 152-class checkpoints are strictly preserved as historical reference.

### B. V2.2 Target 200-Class Checkpoints Status

| Architecture Key | Target Architecture ID | Required Head | Target Resolution | Expected Filename | Actual Status |
|---|---|---:|---|---|---|
| DINOv2 | `vit_base_patch14_reg4_dinov2.lvd142m` | 200 | 224×224 | `best_dinov2_india200.pt` | **Missing on host** (Verified across disk) |
| ViT-B/16 | `vit_base_patch16_224` | 200 | 224×224 | `best_vitb16_india200.pt` | **Missing on host** (Verified across disk) |
| Swin Tiny | `swin_tiny_patch4_window7_224.ms_in22k_ft_in1k` | 200 | 224×224 | `best_swin_tiny_india200.pt` | **Missing on host** (Verified across disk) |
| ConvNeXt Tiny | `convnext_tiny.fb_in22k_ft_in1k` | 200 | 224×224 | `best_convnext_tiny_india200.pt` | **Missing on host** (Verified across disk) |
| EfficientNetV2-B0 | `tf_efficientnetv2_b0.in1k` | 200 | 224×224 | `best_efficientnetv2_b0_india200.pt` | **Missing on host** (Verified across disk) |
| MobileNetV3-Large | `mobilenetv3_large_100` | 200 | 224×224 | `best_mobilenetv3_large_india200.pt` | **Missing on host** (Verified across disk) |

---

## 3. Dataset & Metadata Inventory

### A. Old 152-Class Dataset Configuration
- **Location:** `data/class_mapping.json`, `data/verified_metrics.json`, `data/species_metadata.json`
- **Class Count:** 152
- **Image Count:** 22,741 total (15,305 train / 4,127 val / 3,309 test)
- **Status:** Retained for backward compatibility.

### B. New FishVision India 200 (V2.2) Assets Discovered
- **Authoritative 200-Class Mapping:**
  - Source: `C:\Users\adars\Downloads\FishVision_V2_2_FINAL_RESEARCH_PACKAGE\Regenerated_Evaluation\class_mapping.json`
  - Classes: 200 (Index 0: `Abudefduf bengalensis` to Index 199: `Zebrasoma xanthurum`)
  - Format: Alphabetical ordering of scientific names.
- **Official Test Benchmark Results:**
  - Sources:
    - `C:\Users\adars\Downloads\FishVision_V2_2_FINAL_RESEARCH_PACKAGE\Research_Consolidation\FishVision_V2_2_Official_Test_Results.csv`
    - `C:\Users\adars\Downloads\FishVision_V2_2_FINAL_RESEARCH_PACKAGE\Regenerated_Evaluation\six_model_test_comparison.json`
  - Total Images: 39,932 (Train: 27,786 | Val: 5,964 | Test: 6,182)
- **Bootstrap Statistical Significance Records:**
  - Source: `C:\Users\adars\Downloads\FishVision_V2_2_FINAL_RESEARCH_PACKAGE\bootstrap_ci.json`
  - Resampling: 10,000 iterations, Seed 2026, 95% percentile confidence intervals, McNemar exact two-sided test matrices.
- **Split Distribution Record:**
  - Source: `C:\Users\adars\Downloads\v2_2_split_class_counts.csv`
  - Class Distribution: Perfectly balanced 200 images per species across train/val/test splits.

---

## 4. Hardware and Environment Inventory

- **Runtime Device:** CPU (`DEVICE = "cpu"`)
- **Backend Host & Port:** `http://127.0.0.1:8000`
- **Frontend Host & Port:** `http://127.0.0.1:5173`
- **Python Environment:** `.venv\Scripts\python.exe` (PyTorch 2.x, timm, FastAPI)
- **Node Environment:** Vite 6.3 + React 18.3 + TypeScript
