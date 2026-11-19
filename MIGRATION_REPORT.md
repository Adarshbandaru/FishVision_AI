# Migration Report — FishVision AI V2.2

**Date:** 2026-11-19  
**From:** FishVision V2 (152 Classes, 5 Models)  
**To:** FishVision India 200 V2.2 (200 Classes, 6 Models)  
**Status:** MIGRATION COMPLETE AND VERIFIED  

---

## 1. Executive Summary

The entire FishVision AI application stack (frontend React application, backend FastAPI services, configuration, taxonomy mapping, and evaluation telemetry) has been migrated to **FishVision India 200 V2.2**.

Every hardcoded reference to the legacy 152-class dataset, 22,741 images, and 93.90% accuracy was identified, audited, and replaced with official, unrounded V2.2 data.

---

## 2. Key Architecture & Data Upgrades

| Dimension | Legacy System (V2) | Migrated System (V2.2) |
|---|---|---|
| **Species Count** | 152 species | **200 species** |
| **Dataset Total Images** | 22,741 | **39,932 images** |
| **Training Split** | 15,305 (67.3%) | **27,786 images (69.6%)** |
| **Validation Split** | 4,127 (18.1%) | **5,964 images (14.9%)** |
| **Held-Out Test Split** | 3,309 (14.5%) | **6,182 images (15.5%)** |
| **Evaluated Backbones** | 5 architectures | **6 architectures** (adds EfficientNetV2-B0) |
| **Input Resolution** | DINOv2 at 518×518, others 224×224 | **Standardized 224×224 across all models** |
| **Top-1 SOTA Peak** | 93.90% | **92.12% (DINOv2)** |
| **Top-5 SOTA Peak** | ~96.5% | **97.14% (DINOv2)** |
| **Macro F1 SOTA Peak** | 86.96% | **92.22% (DINOv2)** |
| **Statistical Rigor** | None reported | **95% Bootstrap CIs + McNemar exact $p$-values** |
| **Data Quality Audit** | Pending audit | **68 cross-class conflicts quarantined; zero duplicates** |

---

## 3. Remediated Bugs & Defects

### BUG-01: Primary Verdict Confidence & Species Desynchronization
- **Cause:** In `WorkspacePage.tsx`, the primary verdict header rendered `prediction.consensus.species`, but the confidence percentage was hardcoded to `prediction.results[0].confidence` (DINOv2). When DINOv2 diverged from the majority consensus, a species name was shown with another model's unrelated confidence score.
- **Remediation:** The displayed confidence is now dynamically matched to the displayed species candidate from DINOv2's top-k candidates, preserving semantic fidelity.

### BUG-02: Non-Deterministic Consensus Tie-Breaking
- **Cause:** In `backend/main.py`, consensus was determined using `max(set(predictions), key=predictions.count)`. When two models tied with equal vote count, Python's `set` iteration order caused random, non-reproducible winners.
- **Remediation:** Replaced with `collections.Counter` and explicit deterministic alphabetical tie-breaking across tied species names.

### BUG-03: Hardcoded Model Counts in UI Elements
- **Cause:** Hardcoded `/5` dividers in agreement percentages, concordance bars, and layout grids.
- **Remediation:** Updated all concordance bars, grids, and labels to use dynamic `total_models` (now 6).

---

## 4. Frontend & Backend Verification Summary

1. **Backend API Endpoints:** All 11 registered endpoints verified with HTTP 200 responses:
   - `/health` (version V2.2, 200 classes, 6 models)
   - `/dataset/summary` (provides V2.2 metadata and checkpoint readiness)
   - `/classes` (200 canonical species, alphabetical)
   - `/models` (6 target architectures)
   - `/benchmarks` (6 models, exact V2.2 metrics, bootstrap CIs)
   - `/species` (200 species catalog entries)
   - `/cv/status` (CPU fallback active; YOLO/SAM marked as planned)
2. **Frontend Build:** Full TypeScript compilation and production bundle build verified (`tsc -b && vite build` passed with zero errors in 8.69s).
3. **UI Cohesion:** Dark academic theme, cyan accents, and sidebar navigation preserved across all 6 pages.
