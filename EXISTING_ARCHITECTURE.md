# Existing Architecture — FishVision AI V2 (Pre-Migration)

**Captured:** 2026-11-19 (pre-migration baseline, git commit faa0d3b)

---

## 1. Project Structure

```
FishVision_V2_App/
├── backend/                    # FastAPI Python backend (package)
│   ├── __init__.py
│   ├── main.py                 # 280 lines — FastAPI app, 13 endpoints
│   ├── model_service.py        # 138 lines — model loading, inference, TTA
│   ├── cv_service.py           # 189 lines — saliency ROI + contour masking
│   └── config.py               # 11 lines — ROOT path, dotenv, device
├── frontend/                   # React 18 + Vite 6 + TypeScript
│   ├── src/
│   │   ├── pages/
│   │   │   ├── DashboardPage.tsx      # 310 lines — home dashboard
│   │   │   ├── WorkspacePage.tsx      # 880 lines — recognition workspace
│   │   │   ├── BenchmarksPage.tsx     # benchmark charts/tables
│   │   │   ├── CatalogPage.tsx        # species catalog browser
│   │   │   ├── HistoryPage.tsx        # prediction history
│   │   │   └── MethodologyPage.tsx    # methodology documentation
│   │   ├── services/
│   │   │   └── api.ts                 # 120 lines — Axios API client
│   │   ├── types/
│   │   │   └── index.ts               # 141 lines — TypeScript type definitions
│   │   ├── utils/
│   │   │   └── historyStore.ts        # 50 lines — localStorage history
│   │   ├── components/                # Shared UI components
│   │   └── App.tsx                    # Router + sidebar layout
├── models/
│   └── model_config.json              # 51 lines — 5-model configuration
├── data/
│   ├── class_mapping.json             # 152-class {class_to_idx} mapping
│   ├── verified_metrics.json          # 5-model frozen test metrics
│   ├── species_metadata.json          # 152-species ecological metadata
│   └── demo_samples/                  # Sample images (may be empty)
│       └── sample_manifest.json
├── checkpoints/                       # 5 model checkpoint files (.pth)
│   ├── DINOv2_MasterBest_152.pth      # 330.8 MB
│   ├── ViT_B16_V2_Best_152.pth        # 327.8 MB
│   ├── Swin_Tiny_Best_152.pth         # 105.5 MB
│   ├── ConvNeXt_Tiny_Best_152.pth     # 106.6 MB
│   └── MobileNetV3_Best_152.pth       # 17.0 MB
├── audit_extraction/                  # Pre-migration source code audit
├── tools/                             # Utility scripts
│   ├── port_manager.py
│   ├── check_readiness.py
│   └── test_live_inference.py
├── stitch_v2/                         # Stitch-generated UI screenshots
├── .venv/                             # Python virtual environment
├── run.bat                            # Start backend + frontend
├── stop.bat                           # Stop all servers
├── FIRST_TIME_SETUP.bat               # Initial setup script
├── vite.config.ts                     # Vite config with dynamic port proxy
├── package.json                       # Frontend dependencies
└── requirements.txt                   # Python dependencies
```

---

## 2. Backend Architecture

### Framework
- **FastAPI** + **Uvicorn** (port 8000)
- Run command: `python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000`
- Python virtual environment: `.venv\Scripts\python.exe`

### API Endpoints (13 total)
| Method | Path | Description |
|---|---|---|
| GET | `/health` | System status, device, model count |
| GET | `/models` | List of all model configurations |
| GET | `/classes` | Full list of 152 class names |
| POST | `/predict` | Multi-model inference on uploaded image |
| GET | `/species` | All species metadata (152 entries) |
| GET | `/species/{name}` | Single species metadata |
| GET | `/benchmarks` | Frozen evaluation metrics |
| GET | `/samples/manifest` | Sample specimen gallery |
| GET | `/samples/gallery` | (alias for manifest) |
| GET | `/samples/random` | Random sample (optional species filter) |
| GET | `/samples/image/{filename}` | Serve sample image |
| GET | `/cv/status` | CV module availability |
| POST | `/cv/detect` | Fish ROI detection |
| POST | `/cv/segment` | Contour segmentation |
| POST | `/cv/analyze-combined` | ROI → 5-model classification |

### Model Loading (`backend/model_service.py`)
- Library: `timm` (PyTorch Image Models)
- Device: CPU only (`DEVICE = "cpu"`)
- Thread limit: `max(1, min(4, cpu_count))`
- Model cache: in-memory dict (`_model_cache`) — models cached after first load
- Thread safety: `threading.Lock` around load + inference
- Checkpoint loading: local path → HuggingFace Hub fallback
- State dict handling: strips `module.` prefixes, handles nested keys

### Test-Time Augmentation (TTA)
- **DINOv2 (518×518):** Single view — full square resize to 518×518
- **All 224×224 models:** Two views averaged:
  1. Full-square resize to 224×224
  2. Resize 256 → CenterCrop 224

### Class Mapping Recovery
Priority order:
1. Local `data/class_mapping.json` (class_to_idx)
2. HuggingFace Hub `final_deployment_package/class_mapping.json`
3. Fallback: extract `class_to_idx` from ViT-B/16 checkpoint

### CV Service (`backend/cv_service.py`)
- **Detection:** CPU adaptive saliency (NumPy/OpenCV) — NOT real YOLO
- **Segmentation:** OpenCV contour masking — NOT real SAM
- Both are documented as "planned" in the UI

### Configuration (`models/model_config.json`)
```json
{
  "num_classes": 152,
  "models": [5 entries],
  "class_mapping_candidates": [...]
}
```

---

## 3. Frontend Architecture

### Framework Stack
- **React 18.3** + **TypeScript**
- **Vite 6.3** (dev server, port 5173)
- **TailwindCSS** (custom design system)
- **React Router v7** (client-side routing)
- **Lucide React** (icon library)
- **Axios** (HTTP client)

### Design System
- Dark academic background (`bg-background`)
- Cyan primary accent (`#00ffeb`, `text-primary`)
- Surface layers: `surface-low`, `surface-container`, `surface-highest`
- Sidebar navigation with 6 route links

### Pages and Routing
| Route | Component | Description |
|---|---|---|
| `/` | DashboardPage | Home — dataset stats, model cards, recent specimens |
| `/workspace` | WorkspacePage | Image upload → 5-model inference → results |
| `/benchmarks` | BenchmarksPage | Frozen metrics, charts, model comparison |
| `/catalog` | CatalogPage | 152-species browser (loads from /species) |
| `/history` | HistoryPage | Prediction history (localStorage) |
| `/methodology` | MethodologyPage | Dataset/model/preprocessing documentation |

### Key State (WorkspacePage)
- `selectedFile`, `imagePreview` — uploaded image
- `prediction: PredictionResponse | null` — full 5-model inference result
- `speciesInfo: SpeciesMetadata | null` — fetched after prediction
- `cvMode` — standard / crop_analyze / segment
- `activeResultTab` — 'diagnosis' | 'comparison_experiment'
- `inferenceTimeMs` — total latency display

### API Client (`frontend/src/services/api.ts`)
- Base URL: `http://localhost:8000` (proxied through Vite in dev)
- Methods: predict, getClasses, getBenchmarks, getSpecies, getSamplesManifest, getRandomSample, fetchSampleImageFile, getSampleImageUrl, cvStatus, cvDetect, cvSegment, cvAnalyzeCombined

### Storage
- **No database** — all state is in-memory or localStorage
- Prediction history stored in localStorage via `historyStore.ts`
- Species metadata fetched per-prediction from backend

---

## 4. Data Flow: Image to Prediction

```
User uploads image (WorkspacePage)
  → FileReader → base64 preview
  → FormData → POST /predict
    → FastAPI receives UploadFile
    → PIL.Image.open().convert("RGB")
    → For each of 5 model specs in CONFIG["models"]:
        predict_one(image, spec, top_k=5)
          → _get_tta_batches() → tensor batch
          → _load_model() (cached after first load)
          → model(x) → logits → softmax → topk
          → returns {model, prediction, confidence, top5, latency_ms}
    → consensus: max(set(predictions), key=count)  [BUG-02: non-deterministic]
    → return {results: [...], best_model: "DINOv2", consensus: {...}, total_latency_ms}
  → Frontend receives PredictionResponse
  → WorkspacePage renders:
      - Primary verdict (species + confidence) [BUG-01: confidence mismatch]
      - 5 model result cards
      - Ensemble agreement bar
      - Top-5 probability table
  → historyStore.add(result) → localStorage
```

---

## 5. Known Bugs (Pre-Migration)

| ID | File | Description |
|---|---|---|
| BUG-01 | WorkspacePage.tsx ~L163-575 | Primary verdict shows consensus species but DINOv2 confidence — these can differ when DINOv2 disagrees with majority |
| BUG-02 | main.py L112-114 | `max(set(predictions), key=predictions.count)` — non-deterministic when 2+ species tie |
| BUG-03 | tools/test_live_inference.py L22 | Multiplies already-percentage confidence × 100 (double multiplication) |

---

## 6. External Dependencies

### Python (requirements.txt)
- `fastapi`, `uvicorn`
- `torch`, `torchvision`
- `timm` (model architectures)
- `Pillow` (image processing)
- `numpy`, `opencv-python` (CV service)
- `huggingface_hub` (checkpoint fallback)
- `python-dotenv`

### Node.js (package.json)
- `react`, `react-dom` ^18.3
- `react-router-dom` ^7
- `@vitejs/plugin-react`
- `vite` ^6
- `tailwindcss`
- `lucide-react`
- `axios`
- `typescript`
