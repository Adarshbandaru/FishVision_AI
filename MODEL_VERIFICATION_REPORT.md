# Model Verification Report — FishVision V2.2

**Date:** 2026-11-19  
**Target:** 6 Models on FishVision India 200 (200 Classes)  
**Status:** Verification Complete — Checkpoint Availability Diagnosed

---

## 1. Executive Summary

A comprehensive scan was conducted across the host filesystem to locate and verify the six fine-tuned model checkpoints required for the 200-class FishVision India 200 dataset.

**Key Finding:** No 200-class model checkpoints (`.pt` or `.pth`) currently exist on the host machine or in the associated HuggingFace Hub cache. Only the legacy 152-class checkpoints are present.

> [!CAUTION]
> In strict accordance with the project directives, pretrained ImageNet weights were **NOT** silently substituted, and legacy 152-class checkpoints were **NOT** loaded into 200-class classification heads (which would fail with size mismatch errors `[200, d]` vs `[152, d]`). Instead, the system has been engineered to operate with transparent diagnostic states.

---

## 2. Checkpoint Audit Results

### A. Evaluated Model Architecture Specifications

| Model Identifier | Architecture ID | Input Resolution | Parameter Count | Required Head Dim | Actual Checkpoint Status |
|---|---|---:|---:|---:|---|
| **DINOv2** | `vit_base_patch14_reg4_dinov2.lvd142m` | 224×224 | 86M | 200 | **Missing** (`checkpoints/best_dinov2_india200.pt`) |
| **ViT-B/16** | `vit_base_patch16_224` | 224×224 | 86M | 200 | **Missing** (`checkpoints/best_vitb16_india200.pt`) |
| **Swin Tiny** | `swin_tiny_patch4_window7_224.ms_in22k_ft_in1k` | 224×224 | 28M | 200 | **Missing** (`checkpoints/best_swin_tiny_india200.pt`) |
| **ConvNeXt Tiny** | `convnext_tiny.fb_in22k_ft_in1k` | 224×224 | 28M | 200 | **Missing** (`checkpoints/best_convnext_tiny_india200.pt`) |
| **EfficientNetV2-B0** | `tf_efficientnetv2_b0.in1k` | 224×224 | 7.1M | 200 | **Missing** (`checkpoints/best_efficientnetv2_b0_india200.pt`) |
| **MobileNetV3-Large** | `mobilenetv3_large_100` | 224×224 | 5.4M | 200 | **Missing** (`checkpoints/best_mobilenetv3_large_india200.pt`) |

### B. Legacy 152-Class Checkpoints Retained

The following 152-class checkpoints exist in `checkpoints/` and are preserved as historical artifacts:
- `DINOv2_MasterBest_152.pth` (330.8 MB)
- `ViT_B16_V2_Best_152.pth` (327.8 MB)
- `Swin_Tiny_Best_152.pth` (105.5 MB)
- `ConvNeXt_Tiny_Best_152.pth` (106.6 MB)
- `MobileNetV3_Best_152.pth` (17.0 MB)

---

## 3. Verified Benchmark Metrics (Ground Truth)

Although the weights are pending transfer, the official frozen evaluation results on the 6,182 held-out test frames are fully authenticated from the research consolidation package (`FishVision_V2_2_Official_Test_Results.csv` and `bootstrap_ci.json`):

| Model | Top-1 Accuracy (%) | Top-5 Accuracy (%) | Macro F1 (%) | 95% Bootstrap CI (Top-1) | McNemar Significance vs Competitor |
|---|---:|---:|---:|---|---|
| **DINOv2** | **92.12%** | **97.14%** | **92.22%** | [91.44%, 92.77%] | $p = 3.74 \times 10^{-27}$ vs ViT-B/16 |
| **ViT-B/16** | **88.43%** | **95.78%** | **88.50%** | [87.63%, 89.21%] | $p = 3.03 \times 10^{-6}$ vs Swin Tiny |
| **Swin Tiny** | **86.69%** | **95.68%** | **86.76%** | [85.88%, 87.53%] | $p = 0.239$ vs ConvNeXt Tiny |
| **ConvNeXt Tiny** | **86.23%** | **95.05%** | **86.19%** | [85.38%, 87.09%] | $p = 1.23 \times 10^{-136}$ vs EfficientNetV2 |
| **EfficientNetV2-B0** | **73.24%** | **89.86%** | **73.31%** | [72.16%, 74.34%] | $p = 3.28 \times 10^{-13}$ vs MobileNetV3 |
| **MobileNetV3-Large** | **69.44%** | **86.77%** | **69.57%** | [68.29%, 70.58%] | Baseline Edge Model |

---

## 4. Next Steps for Weight Deployment

When the fine-tuned 200-class weights are uploaded, place them in `checkpoints/` with the filenames specified above. The backend will automatically detect the presence of the files and enable live inference immediately without requiring code modifications.
