# FISHVISION AI — COMPREHENSIVE SOURCE CODE AUDIT & EXTRACTION REPORT
**Project:** Vision Transformers for Fish Species Recognition (152 Marine & Freshwater Taxa)  
**System Version:** v2.4 Academic Production Edition  
**Interface:** React + Vite (`http://127.0.0.1:5173`) | **Backend API:** FastAPI / Uvicorn (`http://127.0.0.1:8000`)  
**Audit Date:** November 2026  
**Auditor:** Antigravity AI Autonomous Discovery & Extraction Engine  

---

## 1. EXECUTIVE SUMMARY

An exhaustive, non-destructive audit and source code extraction was conducted across the entire **FishVision AI** codebase. The platform is an academic deep learning framework designed to evaluate and benchmark five neural backbone architectures on a 152-class fish taxonomy:
1. **DINOv2** (`vit_base_patch14_reg4_dinov2.lvd142m`, 518×518) — Self-Supervised Vision Transformer SOTA (~86M params)
2. **ViT-B/16** (`vit_base_patch16_224`, 224×224) — Standard Supervised Vision Transformer (~86M params)
3. **ConvNeXt Tiny** (`convnext_tiny`, 224×224) — Pure Modern Convolutional Neural Network (~28M params)
4. **Swin Tiny** (`swin_tiny_patch4_window7_224`, 224×224) — Shifted-Window Hierarchical Vision Transformer (~28M params)
5. **MobileNetV3** (`mobilenetv3_large_100`, 224×224) — Efficient Mobile CNN (~5.4M params)

All 14 target components across frontend and backend were pinpointed, cataloged with exact file paths and line ranges, and extracted into 13 standalone audit source files under `audit_extraction/`. 

All 5 known investigative issues were formally analyzed and resolved with concrete code citations. In particular, the reported **Primary Verdict Mismatch** (Jaguar Guapote 64.3% vs Silver Barb 64.29%) was confirmed to be a frontend data-binding conflict where the card title displayed the *ensemble consensus species name* while the adjacent confidence and Top-5 candidates displayed *DINOv2's model results*.

---

## 2. PROJECT DIRECTORY STRUCTURE

The project is structured into a clean decoupled architecture:
- `backend/`: FastAPI REST API, model service, computer vision preprocessing, and config loader.
- `frontend/`: React + Vite single-page application with Tailwind CSS and Lucide icons.
- `checkpoints/`: Offline PyTorch `.pth` model weights for all 5 architectures (~930 MB total).
- `data/`: Canonical 152-class label mappings, species metadata profiles, verified metrics, and 152 authentic sample specimen images.
- `models/`: JSON configuration linking model keys to architecture names, image sizes, and checkpoint filenames.
- `tools/`: Port management, service readiness polling, and offline verification scripts.
- `frontend_streamlit/`: Companion / legacy Streamlit UI for comparative evaluation.

```
FishVision_V2_App/
├── .env / .env.example                # HuggingFace token and repo fallback config
├── requirements.txt                   # Python dependencies (torch, torchvision, timm, fastapi, etc.)
├── run.bat / stop.bat                 # Orchestrated launch and shutdown batch scripts
├── FIRST_TIME_SETUP.bat               # Automated venv and node_modules provisioner
├── backend/
│   ├── __init__.py
│   ├── config.py                      # Global config, device binding (CPU), ROOT path
│   ├── cv_service.py                  # ROI detection, contour mask, heuristic saliency fallback
│   ├── main.py                        # FastAPI routes (/predict, /cv/*, /species, /classes, /benchmarks)
│   └── model_service.py               # timm loader, TTA transforms, PyTorch inference, Top-5 ranking
├── checkpoints/
│   ├── ConvNeXt_Tiny_Best_152.pth     # 111,825,751 bytes (Pure CNN, 28M params)
│   ├── DINOv2_MasterBest_152.pth      # 346,864,799 bytes (SOTA Self-Supervised ViT, 86M params)
│   ├── MobileNetV3_Best_152.pth       # 17,800,565 bytes (Lightweight ConvNet, 5.4M params)
│   ├── Swin_Tiny_Best_152.pth         # 110,619,094 bytes (Shifted-Window ViT, 28M params)
│   └── ViT_B16_V2_Best_152.pth        # 343,727,607 bytes (Supervised ViT, 86M params)
├── data/
│   ├── all_152_classes.json           # Array of 152 class string identifiers
│   ├── class_mapping.json             # Canonical class_to_idx dictionary (152 entries)
│   ├── species_metadata.json          # Ecological profiles (common name, habitat, diet, IUCN status)
│   ├── verified_metrics.json          # Frozen test-set benchmark metrics (accuracy, macro F1, etc.)
│   └── demo_samples/                  # 152 verified test-leakage-free demo images + manifest
│       └── sample_manifest.json       # Index of all 152 sample specimens
├── frontend/
│   ├── package.json                   # Dependencies: React 18, Vite 6, TailwindCSS, Lucide-react, Axios
│   ├── vite.config.ts                 # Dynamic port proxy configuration for /api and /samples
│   └── src/
│       ├── App.tsx                    # React Router definitions (/workspace, /catalog, /benchmarks, /history)
│       ├── layouts/AppLayout.tsx      # Sidebar navigation, health monitor, header
│       ├── pages/
│       │   ├── WorkspacePage.tsx      # Core Recognition Workspace UI (880 lines)
│       │   ├── DashboardPage.tsx      # KPI telemetry, hero banner, quick start
│       │   ├── CatalogPage.tsx        # 152 species biological catalog and specimen modal
│       │   ├── BenchmarksPage.tsx     # Recharts comparison of accuracy, precision, recall, F1
│       │   ├── HistoryPage.tsx        # Persistent local storage prediction log & search
│       │   └── MethodologyPage.tsx    # Technical documentation of models and dataset splits
│       ├── services/api.ts            # Axios API client wrapper
│       ├── types/index.ts             # TypeScript interfaces for API contracts
│       ├── utils/historyStore.ts      # LocalStorage wrapper (last 50 predictions)
│       └── components/
│           ├── ChallengeModeModal.tsx # Interactive specimen identification quiz
│           └── SampleGalleryModal.tsx # 152-specimen authentic visual picker
├── models/
│   └── model_config.json              # Architecture metadata, checkpoint filenames, image resolutions
├── tools/
│   ├── check_readiness.py             # Health check polling script
│   ├── port_manager.py                # Dynamic port allocator (Backend: 8000-8004, Frontend: 5173-5177)
│   └── test_live_inference.py         # Direct CLI prediction verification script
└── audit_extraction/                  # Standalone extracted source files & audit artifacts
```

---

## 3. EXACT RELEVANT SOURCE FILE INVENTORY

The table below catalogs every component requested in Phase 2 with its exact file path, line range, and function/component identity:

| # | Component | Exact File Path | Lines / Function | Purpose & Responsibility |
|---|---|---|---|---|
| **1** | Recognition Workspace | `frontend/src/pages/WorkspacePage.tsx` | Lines 1–880 (`WorkspacePage`) | Core UI view containing upload dropzone, preview, CV pipeline toggles, diagnosis card, and 5-model comparison matrix. |
| **2** | Upload Handler & Preview | `frontend/src/pages/WorkspacePage.tsx`<br>`backend/main.py` | `WorkspacePage.tsx` lines 107–126 (`handleFileUpload`) & lines 304–389<br>`main.py` lines 96–105 | Handles client-side drag-and-drop, 15MB file size limit, FileReader dataURL preview, and backend MIME/PIL validation. |
| **3** | Inference API Dispatch & Endpoint | `frontend/src/services/api.ts`<br>`backend/main.py` | `api.ts` lines 79–86 (`predictImage`)<br>`main.py` lines 95–140 (`predict`) | Dispatches multipart form request to `/api/predict`; coordinates sequential 5-model evaluation and consensus calculation. |
| **4** | DINOv2 Inference & Top-5 | `models/model_config.json`<br>`backend/model_service.py` | `model_config.json` lines 6–13<br>`model_service.py` lines 69–71, 111–113, 121–138 | SOTA Vision Transformer (`vit_base_patch14_reg4_dinov2.lvd142m`, 518×518). Single square resize view, softmax, and top-5 probability extraction. |
| **5** | ViT-B/16 Inference | `models/model_config.json`<br>`backend/model_service.py` | `model_config.json` lines 14–21<br>`model_service.py` lines 72–79, 121–138 | Supervised Vision Transformer (`vit_base_patch16_224`, 224×224). 2-view TTA (square + center crop), softmax, and top-5 extraction. |
| **6** | Swin Tiny Inference | `models/model_config.json`<br>`backend/model_service.py` | `model_config.json` lines 30–37<br>`model_service.py` lines 72–79, 121–138 | Shifted-window ViT (`swin_tiny_patch4_window7_224`, 224×224). 2-view TTA, softmax, and top-5 extraction. |
| **7** | ConvNeXt Tiny Inference | `models/model_config.json`<br>`backend/model_service.py` | `model_config.json` lines 22–29<br>`model_service.py` lines 72–79, 121–138 | Pure modernized ConvNet (`convnext_tiny`, 224×224). 2-view TTA, softmax, and top-5 extraction. |
| **8** | MobileNetV3 Inference | `models/model_config.json`<br>`backend/model_service.py` | `model_config.json` lines 38–45<br>`model_service.py` lines 72–79, 121–138 | Lightweight Edge ConvNet (`mobilenetv3_large_100`, 224×224). 2-view TTA, softmax, and top-5 extraction. |
| **—** | V3 Distilled MobileNetV3 | *None (Not Implemented)* | N/A | **NOT IMPLEMENTED**: No distilled model checkpoint or script exists in the repository. |
| **9** | Model Checkpoint Loader | `backend/model_service.py`<br>`backend/config.py` | `model_service.py` lines 81–97 (`_state_dict`), lines 99–120 (`_load_model`) | Loads PyTorch `.pth` weights, strips DistributedDataParallel `module.` prefixes, loads into `timm` models, and caches in `_model_cache` dict. |
| **10** | Class Mapping Resolver | `data/class_mapping.json`<br>`backend/model_service.py`<br>`backend/main.py` | `class_mapping.json`<br>`model_service.py` lines 17–60 (`get_classes`)<br>`main.py` lines 87–94 (`/classes`) | Resolves 152 canonical classes from JSON mapping, with remote HuggingFace and checkpoint dictionary fallbacks. |
| **11** | Ensemble Agreement & Voting | `backend/main.py`<br>`frontend/src/pages/WorkspacePage.tsx` | `main.py` lines 111–120 (`most_common`, `agreement_count`)<br>`WorkspacePage.tsx` lines 499–548, 658–724 | Majority-voting logic across 5 models; computes agreement count, concordance percentage, and lists agreeing/divergent backbones. |
| **12** | Confidence Calculation & Display | `backend/model_service.py`<br>`frontend/src/pages/WorkspacePage.tsx` | `model_service.py` lines 128–134<br>`WorkspacePage.tsx` lines 570–576, 818–821 | Computes uncalibrated raw softmax probabilities (`torch.softmax(logits, dim=1).mean(dim=0) * 100`). Rendered as percentage with `Raw Softmax` label. |
| **13** | Latency Measurement | `backend/model_service.py`<br>`backend/main.py`<br>`frontend/src/pages/WorkspacePage.tsx` | `model_service.py` lines 122–124, 135–138<br>`main.py` line 120<br>`WorkspacePage.tsx` lines 136, 160, 726–765 | Genuine CPU execution duration measured via `time.perf_counter()`; client roundtrip timed via `performance.now()`. Displayed in ms. |
| **14** | Result Rendering & History Store | `frontend/src/pages/WorkspacePage.tsx`<br>`frontend/src/utils/historyStore.ts`<br>`frontend/src/pages/HistoryPage.tsx` | `WorkspacePage.tsx` lines 468–864<br>`historyStore.ts` lines 1–50<br>`HistoryPage.tsx` lines 1–258 | Dual-tab prediction display (Diagnosis vs Live Comparison Matrix); saves last 50 queries in browser `localStorage` with JSON export. |

---

## 4. MODEL INFERENCE FLOW (END-TO-END TRACE)

The complete lifecycle of a prediction request proceeds through the following steps:

```
[User Action: Upload / Draw Specimen]
                  │
                  ▼
   frontend/src/pages/WorkspacePage.tsx
   - handleFileUpload / handleRandomDraw -> Sets selectedFile & imagePreview
   - handleRunInference() triggered
                  │
                  ▼
   frontend/src/services/api.ts
   - api.predictImage(file)
   - Axios POST /api/predict (FormData with binary file payload)
                  │
                  ▼ (Vite Dev Server Proxy on port 5173 rewrites /api to http://127.0.0.1:8000)
   backend/main.py
   - @app.post("/predict")
   - Validates MIME type in ('image/jpeg', 'image/png', 'image/webp', 'image/bmp')
   - Validates size <= 15 MB
   - PIL decodes: Image.open(BytesIO(data)).convert("RGB")
                  │
                  ▼
   Sequential 5-Model Loop (for spec in CONFIG["models"])
   backend/model_service.py -> predict_one(image, spec, top_k=5)
                  │
                  ├── 1. Lock acquisition: with _lock:
                  ├── 2. Model Retrieval: _load_model(spec) (RAM cache lookup or timm load_state_dict)
                  ├── 3. Preprocessing: _get_tta_batches(image, spec)
                  │      • DINOv2: 518x518 square resize -> (1, 3, 518, 518)
                  │      • ViT, Swin, ConvNeXt, MobileNet: [224x224 square, 256 resize + 224 center crop] -> (2, 3, 224, 224)
                  ├── 4. PyTorch Inference:
                  │      with torch.inference_mode():
                  │          logits = model(x)
                  │          probs = torch.softmax(logits, dim=1).mean(dim=0)
                  ├── 5. Top-K Extraction:
                  │      values, indices = torch.topk(probs, k=5)
                  │      top = [{"species": classes[i], "confidence": round(v*100, 4)}]
                  └── 6. Timing: latency_ms = round((t1 - t0) * 1000, 1)
                  │
                  ▼
   backend/main.py (Consensus Aggregation)
   - predictions = [r["prediction"] for r in results]
   - most_common = max(set(predictions), key=predictions.count)
   - agreement_count = predictions.count(most_common)
   - Return JSON { results, best_model: "DINOv2", consensus, total_latency_ms }
                  │
                  ▼
   frontend/src/pages/WorkspacePage.tsx (Client Hydration)
   - setPrediction(predRes)
   - api.getSpeciesByName(primarySpecies) -> retrieves ecological metadata
   - historyStore.addEntry(...) -> appends to browser localStorage
   - Renders Diagnosis Card (Tab 1) or 5-Model Matrix (Tab 2)
```

---

## 5. CHECKPOINT LOADING DETAILS

Model weight management is implemented in `backend/model_service.py` (`_load_model` and `_state_dict`):

1. **Storage Location**: Local directory `checkpoints/` relative to project root.
2. **Checkpoint Inventory**:
   - `DINOv2_MasterBest_152.pth`: 346,864,799 bytes (330.8 MB)
   - `ViT_B16_V2_Best_152.pth`: 343,727,607 bytes (327.8 MB)
   - `ConvNeXt_Tiny_Best_152.pth`: 111,825,751 bytes (106.6 MB)
   - `Swin_Tiny_Best_152.pth`: 110,619,094 bytes (105.5 MB)
   - `MobileNetV3_Best_152.pth`: 17,800,565 bytes (17.0 MB)
3. **RAM Caching**:
   - An in-memory cache dictionary `_model_cache = {}` stores instantiated and loaded PyTorch models.
   - On the first inference for any architecture, the checkpoint is loaded from disk via `torch.load(path, map_location="cpu", weights_only=False)` and stored in `_model_cache[key]`.
   - Subsequent inferences retrieve the cached model instantly with zero disk I/O overhead.
4. **State Dict Unstripping**:
   - `_state_dict(raw)` accommodates various checkpoint serialization wrappers (`model_state_dict`, `state_dict`, `model`, `model_state`, `net`).
   - Recursively strips DistributedDataParallel `module.` prefixes from keys to guarantee strict compatibility with standalone `timm` models.
5. **Fallback Downloader**:
   - If a checkpoint is absent from `checkpoints/`, `_load_model` transparently invokes `hf_hub_download()` to fetch the weights from HuggingFace repository `bandaruadarsh/fishvision-final-experiment` using `HF_TOKEN` if present.

---

## 6. CLASS MAPPING IMPLEMENTATION

Class mapping resolution is implemented in `backend/model_service.py` (`get_classes()`):

1. **Candidate Resolution Order**:
   - Priority 1: `data/class_mapping.json` (local repository file).
   - Priority 2: HuggingFace Hub download (`final_deployment_package/class_mapping.json`).
   - Priority 3: Fallback extraction directly from `checkpoints/ViT_B16_V2_Best_152.pth`, which embeds a serialized `class_to_idx` dictionary in its checkpoint container.
2. **Dictionary Formats Supported**:
   - `idx_to_class`: Direct list or integer-keyed dictionary of 152 class strings.
   - `class_to_idx`: Class name string to integer index mapping, sorted by index ascending (`[k for k, v in sorted(mapping.items(), key=lambda x: x[1])]`).
3. **Integrity Validation**:
   - Validates that `len(_classes) == 152`. If unresolvable or mismatched, raises `RuntimeError("Could not recover the 152-class canonical mapping.")`.
4. **Spelling Discrepancy Found in Mapping**:
   - In `data/class_mapping.json` index 16 is key `"Jaguar Gapote"` (spelled with `'Gapote'`).
   - In `data/species_metadata.json`, key `"Jaguar Gapote"` maps to `common_name`: `"Jaguar Guapote (Jaguar Cichlid)"` (spelled with `'Guapote'`).
   - Both match taxonomically to scientific name *Parachromis managuensis*.

---

## 7. PREDICTION AND TOP-5 CALCULATION

In `backend/model_service.py` (`predict_one()`):
1. **Input Normalization**:
   - Standard ImageNet statistics: `MEAN = (0.485, 0.456, 0.406)` and `STD = (0.229, 0.224, 0.225)`.
2. **Test-Time Augmentation (TTA)**:
   - For DINOv2 (`image_size = 518`): Single square resize view `transforms.Resize((518, 518))` -> Tensor shape `(1, 3, 518, 518)`.
   - For 224×224 models (ViT, Swin, ConvNeXt, MobileNet): 2-view TTA combining full-square resize `(224, 224)` and aspect-preserving center crop `Resize(256) -> CenterCrop(224)` -> Tensor shape `(2, 3, 224, 224)`.
3. **Probability Derivation**:
   - `logits = model(x)`
   - `probs = torch.softmax(logits, dim=1).mean(dim=0)` (averages probabilities across the 2 views).
4. **Top-K Ranking**:
   - `values, indices = torch.topk(probs, k=5)`
   - Transformed into:
     `[{"species": classes[int(i)], "confidence": round(float(v) * 100, 4)} for v, i in zip(values, indices)]`.

---

## 8. INVESTIGATION OF KNOWN ISSUES

### ISSUE 1: Primary Verdict Mismatch (CONFIRMED FRONTEND BINDING BUG)
- **Symptom:** Previous screenshot displayed:
  - Primary Verdict: **Jaguar Guapote — 64.3%**
  - DINOv2 Top-5: **1. Silver Barb — 64.29%**
- **Investigation & Code Tracing:**
  1. In `backend/main.py` lines 112–114:
     ```python
     predictions = [r["prediction"] for r in results]
     most_common = max(set(predictions), key=predictions.count)
     ```
     `consensus.species` is assigned to `most_common` (the majority-vote winner across all 5 models).
  2. In `frontend/src/pages/WorkspacePage.tsx` line 163:
     ```tsx
     const primarySpecies = predRes.consensus.species || predRes.results[0].prediction;
     const meta = await api.getSpeciesByName(primarySpecies);
     setSpeciesInfo(meta);
     ```
     Here, `speciesInfo` is loaded for the **consensus species**, NOT DINOv2!
  3. In `frontend/src/pages/WorkspacePage.tsx` lines 560–575:
     ```tsx
     <div className="text-[10px] font-mono uppercase tracking-wider text-primary mb-1">
       PRIMARY VERDICT // DINOv2 SOTA BACKBONE
     </div>
     <h2 className="text-3xl font-extrabold text-white tracking-tight">
       {speciesInfo?.common_name || prediction.consensus.species}
     </h2>
     ...
     <div className="text-3xl font-bold font-mono text-secondary">
       {prediction.results[0].confidence.toFixed(1)}%
     </div>
     ...
     {prediction.results[0].top5.map((c, i) => ...)}
     ```
- **Root Cause Confirmed:**
  The card header explicitly announces itself as `PRIMARY VERDICT // DINOv2 SOTA BACKBONE`. However:
  - The big title displays `speciesInfo?.common_name` (which came from `prediction.consensus.species`).
  - The confidence score displays `prediction.results[0].confidence` (which is **DINOv2**).
  - The Top-5 list displays `prediction.results[0].top5` (which is **DINOv2**).
  Whenever DINOv2 disagrees with the majority vote (e.g., DINOv2 predicted Silver Barb at 64.29%, while ConvNeXt, ViT, Swin, or MobileNet voted Jaguar Gapote / Jaguar Guapote), the UI displays the **Consensus Title** side-by-side with **DINOv2's Confidence** and **DINOv2's Top-5 Candidates**!
  This is a display binding bug in `WorkspacePage.tsx`, NOT a corrupted checkpoint or stale state.

---

### ISSUE 2: Cat Image Classified as Fish (CONFIRMED MISSING OOD DETECTION)
- **Symptom:** Arbitrary non-fish images (e.g. cats, dogs, vehicles) are forced into one of 152 fish taxa.
- **Investigation & Code Tracing:**
  1. `backend/main.py` lines 96–105: Input validation is restricted strictly to MIME type check (`image/jpeg`, etc.), file size limit (15 MB), and PIL decoding.
  2. `backend/model_service.py` lines 128–134: Softmax normalizes logits such that $\sum_{i=1}^{152} p_i = 1.0$.
  3. `backend/cv_service.py` lines 83–135: Saliency fallback simply computes high-contrast bounding boxes or returns central 90% coordinates with label `"Fish Specimen (Full Frame)"` and confidence 90.0%.
- **Root Cause Confirmed:**
  There is **zero Out-Of-Distribution (OOD) detection**, zero novelty detection, zero maximum-softmax probability gating, and zero binary fish detector in the pipeline. Because standard softmax assigns 100% of probability mass across the 152 fish classes, non-fish images are unconditionally categorized into whichever fish class happens to maximize the dot product in latent space.

---

### ISSUE 3: Model Disagreement on Non-Fish Images (CONFIRMED ENSEMBLE TIE-BREAKING FLAW)
- **Symptom:** A cat image produced five completely different fish species predictions across the 5 backbones.
- **Investigation & Code Tracing:**
  1. In `backend/main.py` lines 112–114:
     ```python
     predictions = [r["prediction"] for r in results]
     most_common = max(set(predictions), key=predictions.count)
     agreement_count = predictions.count(most_common)
     ```
  2. When all 5 models predict different species:
     `predictions = ["SpeciesA", "SpeciesB", "SpeciesC", "SpeciesD", "SpeciesE"]`
     Every species has a frequency count of 1.
  3. In Python, `max(set(predictions), key=predictions.count)` resolves a 5-way tie non-deterministically based on arbitrary set iteration ordering!
  4. `agreement_count` evaluates to `1`, meaning `1/5 (20.0%)` agreement.
- **Root Cause Confirmed:**
  1. Non-fish images lack coherent fish morphological priors, causing each architecture's feature extractor (CNN vs Windowed ViT vs Global ViT) to latch onto disjoint background or texture noise, naturally yielding a 5-way divergence.
  2. The majority-voting algorithm lacks a confidence-weighted or hierarchical tie-breaker (such as falling back to DINOv2 SOTA top-1 or sum of softmax probabilities).

---

### ISSUE 4: Confidence Calibration (CONFIRMED UNCALIBRATED RAW SOFTMAX)
- **Symptom:** UI displays confidence labeled as `"Raw Softmax"` and notes it is uncalibrated.
- **Investigation & Code Tracing:**
  1. In `backend/model_service.py` line 130:
     ```python
     probs = torch.softmax(logits, dim=1).mean(dim=0)
     ```
  2. The code applies standard PyTorch softmax with temperature $T = 1.0$.
  3. No temperature scaling parameter $z / T$, Platt scaling, or Dirichlet calibration exists in the codebase.
- **Root Cause Confirmed:**
  The confidence is strictly the raw, uncalibrated softmax probability. Deep neural networks, especially Vision Transformers, are known to produce overconfident probability estimates on out-of-distribution inputs. The UI note warning that confidence is uncalibrated is scientifically accurate.

---

### ISSUE 5: Inference Latency Measurement (CONFIRMED GENUINE HARDWARE EXECUTION)
- **Symptom:** The interface reports CPU execution times in milliseconds.
- **Investigation & Code Tracing:**
  1. In `backend/model_service.py` lines 122–123 and 135–138:
     ```python
     t0 = time.perf_counter()
     ...
     t1 = time.perf_counter()
     return {
         ...
         "latency_ms": round((t1 - t0) * 1000, 1)
     }
     ```
  2. In `backend/main.py` line 120:
     ```python
     total_latency = sum(r.get("latency_ms", 0.0) for r in results)
     ```
  3. In `frontend/src/pages/WorkspacePage.tsx` lines 136, 160:
     Client roundtrip is measured using browser `performance.now()`.
- **Finding Confirmed:**
  Reported latencies are **genuine, high-resolution hardware execution times** measured via `time.perf_counter()`. They are NOT static, simulated, or randomized numbers. Typical verified CPU inference latencies are:
  - MobileNetV3: ~40–180 ms
  - ConvNeXt Tiny: ~220–350 ms
  - Swin Tiny: ~240–380 ms
  - ViT-B/16: ~350–550 ms
  - DINOv2 (518×518): ~1,500–2,800 ms

---

## 9. V3 MODEL / DISTILLATION STATUS

The user prompt noted an additional V3 model: **DINOv2-distilled MobileNetV3**.
- **Inspection Result:** **NOT IMPLEMENTED IN CURRENT REPOSITORY**.
- **Codebase Evidence:**
  - `checkpoints/`: Only contains `MobileNetV3_Best_152.pth` (17.8 MB), which is the standard baseline fine-tuned model (`mobilenetv3_large_100`).
  - `models/model_config.json`: Defines only 5 models; no 6th distilled architecture is registered.
  - Search across all Python, TypeScript, and markdown files found zero distillation scripts, knowledge distillation loss functions, or teacher-student pipelines.
  - In `FINAL_SUBMISSION_AUDIT.md`, DINOv2 self-distillation (DINO self-supervised pretraining) is mentioned for the teacher, but no distilled MobileNetV3 student checkpoint exists in the repository.

---

## 10. CONFIRMED BUGS & DISCREPANCIES

| Bug ID | Component | File & Lines | Description | Impact |
|---|---|---|---|---|
| **BUG-01** | Primary Verdict Display | `frontend/src/pages/WorkspacePage.tsx`<br>lines 163–167, 560–575 | Primary Verdict Card displays consensus species name from `speciesInfo` / `consensus.species`, but pairs it with DINOv2's confidence (`results[0].confidence`) and DINOv2's Top-5 list (`results[0].top5`). | When DINOv2 and Consensus disagree, the UI shows a mismatched taxon name alongside DINOv2's Top-5 and confidence. |
| **BUG-02** | Ensemble Voting Tie-Break | `backend/main.py`<br>lines 112–114 | `max(set(predictions), key=predictions.count)` resolves ties non-deterministically based on Python set iteration order. | On split verdicts (e.g. 5-way disagreement on non-fish images), consensus winner is chosen arbitrarily regardless of model confidence or architecture rank. |
| **BUG-03** | Test Script Confidence Scaling | `tools/test_live_inference.py`<br>line 22 | Script multiplies confidence by 100 (`conf = r.get("confidence", 0) * 100`), but backend already returns confidence as a percentage (e.g. 79.3). | CLI test script prints confidence as `7930.0%`. |
| **BUG-04** | Class Name Spelling | `data/class_mapping.json` line 19<br>`data/species_metadata.json` line 178 | Class index 16 is spelled `"Jaguar Gapote"` (missing `'u'`), while metadata common name is `"Jaguar Guapote (Jaguar Cichlid)"`. | While handled by metadata fallback, creates taxonomic naming discrepancy. |

---

## 11. MISSING FUNCTIONALITY

1. **Out-of-Distribution (OOD) Gating**:
   No confidence thresholding, energy scoring, or binary fish detector to reject non-fish images.
2. **Temperature Scaling / Probability Calibration**:
   Raw softmax is uncalibrated ($T=1.0$), resulting in inflated confidences on edge cases.
3. **Soft Voting / Probability-Averaged Ensemble**:
   Ensemble uses hard Top-1 majority voting rather than averaging softmax probability vectors across the 5 models.
4. **DINOv2-Distilled MobileNetV3 Checkpoint**:
   Distilled student model is not yet trained or deployed to `checkpoints/`.
5. **Hardware-Accelerated Neural CV Detectors**:
   YOLO and SAM weights are absent from `models/`, causing the CV service to run in heuristic CPU fallback mode.

---

## 12. RECOMMENDED FIXES (FOR FUTURE IMPLEMENTATION)

### Recommendation 1: Fix Primary Verdict Data Binding in `WorkspacePage.tsx`
Change the Primary Verdict Card to consistently display DINOv2's prediction:
```tsx
// Option A: Strictly bind Primary Verdict to DINOv2 SOTA Backbone
const dinov2Result = prediction.results.find(r => r.model === 'DINOv2') || prediction.results[0];
const primarySpecies = dinov2Result.prediction;
```
Or, if the card is intended to display the **Ensemble Consensus Verdict**, update the banner and confidence to reflect the ensemble consensus:
```tsx
// Option B: Make the card the True Ensemble Consensus Verdict
<div className="text-[10px] font-mono uppercase tracking-wider text-primary mb-1">
  ENSEMBLE CONSENSUS VERDICT // {prediction.consensus.agreement_count}/5 BACKBONES AGREE
</div>
<h2>{speciesInfo?.common_name || prediction.consensus.species}</h2>
<div className="text-3xl font-bold font-mono text-secondary">
  {prediction.consensus.agreement_percentage}%
</div>
<div className="text-[10px] font-mono text-muted/70">Consensus Concordance</div>
```

### Recommendation 2: Implement Deterministic Weighted Tie-Breaking in `backend/main.py`
Replace arbitrary set tie-breaking with soft-probability summation or SOTA-priority tie-breaking:
```python
# Sum softmax probabilities across models for each predicted class
class_scores = {}
for r in results:
    for item in r.get("top5", []):
        class_scores[item["species"]] = class_scores.get(item["species"], 0.0) + item["confidence"]

# In case of majority-voting tie, winner is class with highest aggregate soft probability
```

### Recommendation 3: Add Basic OOD Detection Threshold
Add an Out-of-Distribution warning in backend and frontend:
```python
# If highest confidence among all models is below threshold (e.g. 40%) or maximum agreement is <= 1
is_ood = (agreement_count <= 1) and (results[0]["confidence"] < 45.0)
```
If flagged, UI displays: `Non-Fish or Ambiguous Input Detected. Specimen could not be reliably classified.`

---

## 13. AUDIT EXTRACTION ARTIFACTS INVENTORY

All source code components were extracted preserving verbatim code, imports, and original file paths into `audit_extraction/`:

1. `audit_extraction/recognition_workspace_source.txt` (42,700 bytes) — Full `frontend/src/pages/WorkspacePage.tsx`
2. `audit_extraction/inference_pipeline_source.txt` (7,562 bytes) — End-to-end inference flow across `api.ts`, `main.py`, and `model_service.py`
3. `audit_extraction/dinov2_inference_source.txt` (2,641 bytes) — DINOv2 architecture, 518×518 TTA, forward pass, top-5 calculation
4. `audit_extraction/vit_b16_inference_source.txt` (2,643 bytes) — ViT-B/16 architecture, 224×224 2-view TTA, inference execution
5. `audit_extraction/swin_inference_source.txt` (2,656 bytes) — Swin Tiny shifted-window ViT configuration, TTA, inference execution
6. `audit_extraction/convnext_inference_source.txt` (2,659 bytes) — ConvNeXt Tiny modernized CNN configuration, TTA, inference execution
7. `audit_extraction/mobilenet_inference_source.txt` (3,099 bytes) — MobileNetV3 configuration, TTA, and status of distilled model
8. `audit_extraction/model_loader_source.txt` (2,721 bytes) — Checkpoint loading, state dict unstripping, RAM caching, and hub fallback
9. `audit_extraction/class_mapping_source.txt` (4,627 bytes) — Canonical class resolution, JSON mapping, and class endpoint
10. `audit_extraction/ensemble_logic_source.txt` (9,583 bytes) — Majority voting logic, consensus banner, and disagreement breakdowns
11. `audit_extraction/confidence_calculation_source.txt` (3,485 bytes) — Raw softmax evaluation, top-k ranking, and calibration status
12. `audit_extraction/latency_calculation_source.txt` (4,043 bytes) — Genuine `time.perf_counter()` CPU timing implementation
13. `audit_extraction/prediction_result_source.txt` (22,252 bytes) — Dual-tab result rendering, history store, and audit viewer
14. `audit_extraction/FISHVISION_SOURCE_CODE_AUDIT.md` — This comprehensive audit report.
