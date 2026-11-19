# Migration Plan: FishVision AI V2.2 (FishVision India 200)

**Date:** 2026-11-19  
**Status:** In Execution  
**Target:** Fully migrated full-stack application for FishVision India 200 V2.2  

---

## 1. Scope and Strategy

Migrate the existing FishVision AI application from the 152-class setup to the **FishVision India 200 (V2.2)** dataset and benchmark framework.
The migration must strictly preserve existing user workflows, UI dark-academic aesthetics, and operational stability.

---

## 2. Phase-by-Phase Roadmap

### Phase 1: Inspection, Discovery & Baselining [COMPLETED]
- [x] Full filesystem audit for models, weights, data files, and configs.
- [x] Identify all 152-class hardcoded dependencies.
- [x] Git pre-migration commit (`faa0d3b`).
- [x] Author audit documents: `MIGRATION_AUDIT.md`, `EXISTING_ARCHITECTURE.md`, `MODEL_AND_DATA_INVENTORY.md`, `MIGRATION_PLAN.md`.

### Phase 2: Dataset Integration (FishVision India 200) [IN PROGRESS]
- [ ] Ingest authoritative 200-class mapping (`data/india200_class_mapping.json`).
- [ ] Generate split counts dataset (`data/india200_split_counts.json`) from `v2_2_split_class_counts.csv`.
- [ ] Structure species metadata catalog for the 200 species (`data/india200_species_metadata.json`).

### Phase 3 & 4: Model Configuration & Frozen Benchmark Metrics
- [ ] Migrate `models/model_config.json` to 200 classes, 6 models (add EfficientNetV2-B0), 224×224 resolution for all architectures.
- [ ] Set `checkpoints_available: false` with descriptive runtime diagnostics.
- [ ] Generate `data/india200_verified_metrics.json` with exact unrounded evaluation metrics, 95% bootstrap CI, and McNemar test statistics.

### Phase 5: Backend API Migration
- [ ] Update `backend/config.py` with V2.2 constants and paths.
- [ ] Update `backend/model_service.py` for 200 classes, removing 518 DINOv2 override, gracefully handling missing checkpoints.
- [ ] Update `backend/main.py`:
  - Fix BUG-02 (deterministic alphabetical tie-breaking for consensus).
  - Add `GET /dataset/summary` endpoint.
  - Expose V2.2 dataset and model metadata across existing endpoints.
  - Maintain backward compatibility.

### Phase 6: Frontend Migration
- [ ] `frontend/src/types/index.ts`: update interfaces for 200 classes, 6 models, and checkpoint availability flags.
- [ ] `frontend/src/services/api.ts`: add dataset summary API method.
- [ ] `frontend/src/pages/DashboardPage.tsx`: update metrics (92.12%, 39,932 images, 200 species, 6 models).
- [ ] `frontend/src/pages/WorkspacePage.tsx`: fix BUG-01 (align primary verdict confidence and species name), support 6 models.
- [ ] `frontend/src/pages/BenchmarksPage.tsx`: render 6 models with bootstrap CIs and official metrics.
- [ ] `frontend/src/pages/MethodologyPage.tsx`: update architecture descriptions, input sizes, and data audit notes.
- [ ] `frontend/src/pages/CatalogPage.tsx`: adapt to 200-class catalog data.
- [ ] `frontend/src/pages/HistoryPage.tsx`: support 6-model predictions in history store.

### Phase 7 & 8: Bug Remediation & Feature Clarification
- [ ] Remediate BUG-01 (Workspace confidence mismatch).
- [ ] Remediate BUG-02 (Backend non-deterministic voting).
- [ ] Clearly document operational reality of CV tools (Adaptive Saliency active; YOLO/SAM marked as planned research modules).

### Phase 9: Verification & Testing
- [ ] Execute backend syntax and import sanity checks.
- [ ] Run Vite/TypeScript build check (`npm run build`).
- [ ] Validate API endpoint responses.

### Phase 10: Final Documentation
- [ ] Produce `MIGRATION_REPORT.md`
- [ ] Produce `API_TEST_REPORT.md`
- [ ] Produce `MODEL_VERIFICATION_REPORT.md`
- [ ] Produce `DATASET_VALIDATION_REPORT.md`
- [ ] Produce `FINAL_RUN_INSTRUCTIONS.md`
