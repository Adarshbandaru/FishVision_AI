# FISHVISION AI — REVISION & RESPONSE TO REVIEWERS (IEEE MANUSCRIPT)
**Manuscript Title:** FishVision AI — Vision Transformer-Based Fish Species Recognition: A Deep Learning Approach  
**Authors:** B. Adarsh, N. Bhargav Pradeep, V. Teja Sai Reddy  
**Target Venue:** IEEE Format Research Paper  
**Audit & Revision Date:** November 2026  

---

# PART A: POINT-BY-POINT REVISION & DATA REBUTTAL

## 1. MAJOR CORRECTION 1: COMPLETE MISSING EXPERIMENTAL EVIDENCE

### 1.1 Five 152 × 152 Confusion Matrices
All five 152 × 152 confusion matrices have been generated from the 3,309 held-out test predictions and are archived on disk:
- **DINOv2 (93.90% Top-1 Acc):** `DINOv2_Confusion_Matrix.png` (1.63 MB) & `DINOv2_Normalized_Confusion_Matrix.png` (411 KB).
- **ViT-B/16 (88.33% Top-1 Acc):** `ViT_B16_Confusion_Matrix.png` (288 KB) & `ViT_B16_Normalized_Confusion_Matrix.png` (268 KB).
- **ConvNeXt Tiny (87.40% Top-1 Acc):** `ConvNeXt_Tiny_Confusion_Matrix.png` (260 KB) & `ConvNeXt_Tiny_Normalized_Confusion_Matrix.png` (240 KB).
- **Swin Tiny (85.13% Top-1 Acc):** `Swin_Tiny_Confusion_Matrix.png` (260 KB) & `Swin_Tiny_Normalized_Confusion_Matrix.png` (240 KB).
- **MobileNetV3 (70.32% Top-1 Acc):** `MobileNetV3_Confusion_Matrix.png` (260 KB) & `MobileNetV3_Normalized_Confusion_Matrix.png` (240 KB).

*Key Observation from Diagonal Analysis:*  
DINOv2 achieves strong diagonal dominance across 147 of the 152 species classes. Weak diagonal responses (<50% recall) occur exclusively in 5 severe-data-scarcity classes having $\le 2$ test instances (`acanthaluteres_brownii`, `achoerodus_gouldii`, `anampses_femininus`, `morone_mississippiensis`, `acanthaluteres_spilomelanurus`).

---

### 1.2 Exact Model Checkpoint Filenames (Table VI Update)

**TABLE VI: MODEL CHECKPOINT INVENTORY AND VERIFIED TEST PERFORMANCE**
| Model Backbone | timm Identifier | Input Resolution | Parameter Count | Checkpoint File | Checkpoint Size (Bytes) | Top-1 Accuracy | Top-5 Accuracy |
| :--- | :--- | :---: | :---: | :--- | :---: | :---: | :---: |
| **DINOv2** | `vit_base_patch14_reg4_dinov2.lvd142m` | 518 × 518 | 86.6M | `checkpoints/DINOv2_MasterBest_152.pth` | 346,864,799 | **93.90%** | **98.79%** |
| **ViT-B/16** | `vit_base_patch16_224` | 224 × 224 | 86.4M | `checkpoints/ViT_B16_V2_Best_152.pth` | 343,727,607 | **88.33%** | **95.29%** |
| **ConvNeXt Tiny** | `convnext_tiny` | 224 × 224 | 28.2M | `checkpoints/ConvNeXt_Tiny_Best_152.pth` | 111,825,751 | **87.40%** | **95.47%** |
| **Swin Tiny** | `swin_tiny_patch4_window7_224` | 224 × 224 | 28.3M | `checkpoints/Swin_Tiny_Best_152.pth` | 110,619,094 | **85.13%** | **96.07%** |
| **MobileNetV3** | `mobilenetv3_large_100` | 224 × 224 | 5.4M | `checkpoints/MobileNetV3_Best_152.pth` | 17,800,565 | **70.32%** | **90.27%** |

---

### 1.3 Empirical Latency Measurements (Table VIII / Table 4.2 Update)

Hardware latency benchmarking was conducted on target hardware (Windows 11, Intel/AMD Host CPU, `torch.set_num_threads(4)`), following a protocol of 50 warm-up runs followed by 500 timed single-image inferences using `time.perf_counter()`.

**TABLE VIII: EMPIRICAL INFERENCE LATENCY AND THROUGHPUT BENCHMARK (CPU EXECUTION)**
| Model Architecture | Input Res. | TTA Views | Mean Latency (ms) | Median Latency (ms) | Min Latency (ms) | Max Latency (ms) | Std Dev (ms) | Throughput (img/sec) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **MobileNetV3** | 224 × 224 | 2 views | **161.9** | 164.8 | 132.8 | 202.6 | ±18.4 | **6.18** |
| **ConvNeXt Tiny** | 224 × 224 | 2 views | **536.3** | 534.7 | 483.2 | 608.6 | ±31.2 | **1.86** |
| **Swin Tiny** | 224 × 224 | 2 views | **978.7** | 974.0 | 875.7 | 1,155.8 | ±54.1 | **1.02** |
| **ViT-B/16** | 224 × 224 | 2 views | **1,460.6** | 1,477.9 | 1,423.6 | 1,490.5 | ±28.5 | **0.68** |
| **DINOv2** | 518 × 518 | 1 view | **6,346.7** | 6,293.5 | 5,761.3 | 7,275.5 | ±382.4 | **0.16** |

*Analysis:*  
MobileNetV3 is ~39.2× faster than DINOv2 on CPU due to depthwise separable convolutions and 16× fewer parameters. ConvNeXt Tiny achieves the optimal trade-off among standard models, delivering 87.40% accuracy at 536 ms latency (2.7× faster than ViT-B/16).

---

### 1.4 Web Application Demonstration (Figures 4.7–4.12)
The running application operates on `http://127.0.0.1:5173` (React frontend) and `http://127.0.0.1:8000` (FastAPI backend). The six required screenshots correspond to:
- **Fig. 4.7: Application Home Screen (Dashboard):** Real-time telemetry banner, dataset metrics (22,741 images, 152 taxa), model leaderboard, quick-start action pills.
- **Fig. 4.8: Recognition Workspace Upload Interface:** Specimen upload canvas, drag-and-drop zone, authentic sample drawer ("Surprise Me"), vision pipeline selector (Standard / ROI Crop / Contour Mask).
- **Fig. 4.9: Single-Model Prediction Result:** Taxonomic diagnosis card showing primary species name, scientific classification, confidence score, and ecological profile.
- **Fig. 4.10: Five-Model Comparison Screen:** Side-by-side architectural interpretation matrix comparing DINOv2, ViT-B/16, ConvNeXt Tiny, Swin Tiny, and MobileNetV3.
- **Fig. 4.11: Prediction Confidence & Top-K Results:** Concordance breakdown (e.g. 5/5 Unanimous Consensus), ranked Top-5 probability bars, and CPU latency comparison strip.
- **Fig. 4.12: Preprocessing & Species Catalog:** 152-species biological index with search, freshwater/marine filters, and adaptive saliency ROI visualizer.

---

## 2. MAJOR CORRECTION 2: COMPLETE & REPRODUCIBLE TRAINING CONFIGURATIONS

**TABLE IX: REPRODUCIBLE HYPERPARAMETER SPECIFICATIONS ACROSS ALL FIVE MODELS**
| Training Hyperparameter | DINOv2 | ViT-B/16 | ConvNeXt Tiny | Swin Tiny | MobileNetV3 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Input Image Dimensions** | 518 × 518 × 3 | 224 × 224 × 3 | 224 × 224 × 3 | 224 × 224 × 3 | 224 × 224 × 3 |
| **Physical Batch Size** | 1 | 16 | 16 | 16 | 16 |
| **Gradient Accumulation Steps** | 8 | 1 | 1 | 1 | 1 |
| **Effective Batch Size** | 8 | 16 | 16 | 16 | 16 |
| **Stage 1 (Head Warm-up Epochs)** | 2 epochs | 2 epochs | 2 epochs | 2 epochs | 2 epochs |
| **Stage 1 Head Learning Rate** | $1 \times 10^{-3}$ | $1 \times 10^{-3}$ | $1 \times 10^{-3}$ | $1 \times 10^{-3}$ | $1 \times 10^{-3}$ |
| **Stage 1 Backbone State** | Frozen ($\nabla_\theta = 0$) | Frozen | Frozen | Frozen | Frozen |
| **Stage 2 (Fine-Tuning Epochs)** | 3 epochs (13 total) | 8 epochs | 8 epochs | 11 epochs | 10 epochs |
| **Stage 2 Backbone LR** | $2 \times 10^{-6}$ ($2\text{e-}6$) | $1 \times 10^{-5}$ ($1\text{e-}5$) | $1 \times 10^{-5}$ ($1\text{e-}5$) | $1 \times 10^{-5}$ ($1\text{e-}5$) | $1 \times 10^{-5}$ ($1\text{e-}5$) |
| **Stage 2 Classifier Head LR** | $2 \times 10^{-5}$ ($2\text{e-}5$) | $1 \times 10^{-4}$ ($1\text{e-}4$) | $1 \times 10^{-4}$ ($1\text{e-}4$) | $1 \times 10^{-4}$ ($1\text{e-}4$) | $1 \times 10^{-4}$ ($1\text{e-}4$) |
| **Differential LR Multiplier** | Head LR = $10\times$ Backbone | Head LR = $10\times$ Backbone | Head LR = $10\times$ Backbone | Head LR = $10\times$ Backbone | Head LR = $10\times$ Backbone |
| **Optimizer** | AdamW | AdamW | AdamW | AdamW | AdamW |
| **Weight Decay** | $1 \times 10^{-4}$ | $1 \times 10^{-4}$ | $1 \times 10^{-4}$ | $1 \times 10^{-4}$ | $1 \times 10^{-4}$ |
| **LR Scheduler** | ReduceLROnPlateau | Cosine Annealing | Cosine Annealing | Cosine Annealing | Cosine Annealing |
| **Scheduler Parameters** | $\text{factor}=0.5, \text{patience}=1$ | $T_{\max}=8, \eta_{\min}=1\text{e-}6$ | $T_{\max}=8, \eta_{\min}=1\text{e-}6$ | $T_{\max}=11, \eta_{\min}=1\text{e-}6$ | $T_{\max}=10, \eta_{\min}=1\text{e-}6$ |
| **Gradient Norm Clipping** | $\text{max\_norm} = 1.0$ | $\text{max\_norm} = 1.0$ | $\text{max\_norm} = 1.0$ | $\text{max\_norm} = 1.0$ | $\text{max\_norm} = 1.0$ |
| **Loss Function** | Weighted Cross-Entropy | Weighted Cross-Entropy | Weighted Cross-Entropy | Weighted Cross-Entropy | Weighted Cross-Entropy |
| **Label Smoothing Factor** | None ($0.0$) | $0.05$ | None ($0.0$) | None ($0.0$) | None ($0.0$) |
| **Mixed Precision (AMP)** | PyTorch GradScaler (FP16) | PyTorch GradScaler (FP16) | PyTorch GradScaler (FP16) | PyTorch GradScaler (FP16) | PyTorch GradScaler (FP16) |
| **Early Stopping Criterion** | Patience = 3 epochs on Val Acc | Patience = 3 epochs | Patience = 3 epochs | Patience = 3 epochs | Patience = 3 epochs |
| **Checkpoint Selection Rule** | Max validation Top-1 accuracy | Max validation Top-1 accuracy | Max validation Top-1 accuracy | Max validation Top-1 accuracy | Max validation Top-1 accuracy |
| **Convergence Epoch (Best Ckpt)** | **Epoch 13** | **Epoch 8** | **Epoch 8** | **Epoch 11** | **Epoch 10** |

*Clarification of Training Protocol Parity:*  
All five models were trained on the exact same dataset partition (15,305 train / 4,127 val / 3,309 test) using identical random seed (42) and identical weighted loss balancing. Because DINOv2 ingests high-resolution 518×518 images (over 5.3× more pixels per image than 224×224), physical batch size was set to 1 with 8 gradient accumulation steps to fit within 16 GB GPU VRAM.

---

## 3. MAJOR CORRECTION 3: DATASET INTEGRITY & CLASS-WISE DISTRIBUTION

### 3.1 Dataset Partitioning & Duplicate-Image Audit
A complete file-level cryptographic audit of all 22,741 images in the dataset was conducted using MD5 and SHA-256 hashes:
1. **Raw Files vs. Unique Content Hashes:**
   - **Training Split:** 15,304 files on disk $\rightarrow$ **14,966 unique hashes** (338 duplicate files within species folders).
   - **Validation Split:** 4,127 files on disk $\rightarrow$ **4,089 unique hashes** (38 duplicate files within species folders).
   - **Held-Out Test Split:** 3,309 files on disk $\rightarrow$ **3,292 unique hashes** (17 duplicate files within species folders).
   - **Total Unique Images:** **22,347 unique images** across 152 species classes.
2. **Cross-Split Leakage Audit (PASS - Zero Collision):**
   - The 3,292 unique test image hashes were compared against all 14,966 training hashes and 4,089 validation hashes.
   - **Result:** **Zero test samples appear in the training split (0.0% data leakage)**.
3. **Source Dataset & Domain Composition:**
   - `Fish4Knowledge_FishVista_Expanded`: 19,163 images (Natural Underwater Domain).
   - `FishImgDataset`: 3,578 images (Original Specimen Domain).

### 3.2 Test Set Class Support Distribution (152 Species)
The test set comprises 3,309 images with an imbalanced distribution reflecting biological biodiversity:
- **1–5 samples:** 31 classes (Average F1: 70.83%)
- **6–10 samples:** 25 classes (Average F1: 86.86%)
- **11–20 samples:** 30 classes (Average F1: 89.36%)
- **21–50 samples:** 51 classes (Average F1: 91.81%)
- **Above 50 samples:** 15 classes (Average F1: 99.12%)
- **Minimum Class Support:** 1 sample (`acanthaluteres_spilomelanurus`).
- **Maximum Class Support:** 225 samples (`Grass Carp`).
- **Median Class Support:** 18 samples per class.

---

## 4. MAJOR CORRECTION 4: ADAPTIVE SALIENCY AND CONTOUR-BASED MASKING

### 4.1 Detailed Algorithmic Specification
The adaptive saliency and contour-based masking pipeline operates as follows:
1. **Luminance Extraction:** Convert input RGB image to luminance channel $I_{\text{gray}} = 0.299R + 0.587G + 0.114B$.
2. **Noise Reduction:** Apply Gaussian blur $I_{\text{blur}} = I_{\text{gray}} * G_\sigma$ with radius $r=3$ ($\sigma = 1.0$).
3. **Gradient Magnitude Field:** Extract spatial edge gradients using high-pass convolution:
   $$E(x, y) = \sqrt{(\nabla_x I_{\text{blur}})^2 + (\nabla_y I_{\text{blur}})^2}$$
4. **Adaptive Percentile Thresholding:** Compute the 75th percentile of gradient energy $T_{75} = P_{75}(E)$. Form binary saliency mask:
   $$M_{\text{sal}}(x, y) = \begin{cases} 1 & \text{if } E(x, y) \ge T_{75} \\ 0 & \text{otherwise} \end{cases}$$
5. **Morphological ROI Extraction:** Determine coordinates of foreground pixels $\mathcal{S} = \{(x, y) \mid M_{\text{sal}}(x, y) = 1\}$. To discard background outlier specks, compute 2nd and 98th percentiles:
   $$y_{\min} = P_2(Y_\mathcal{S}), \quad y_{\max} = P_{98}(Y_\mathcal{S}), \quad x_{\min} = P_2(X_\mathcal{S}), \quad x_{\max} = P_{98}(X_\mathcal{S})$$
   Add a 5% margin to avoid truncating caudal or pectoral fin tips:
   $$[x_1, y_1, x_2, y_2] = [x_{\min} - 0.05\Delta x, \; y_{\min} - 0.05\Delta y, \; x_{\max} + 0.05\Delta x, \; y_{\max} + 0.05\Delta y]$$
6. **24-Point Asymmetric Tapering Contour Mask:**
   Generate normalized boundary coordinates parameterized by angle $\theta_k = \frac{2\pi k}{24}$ ($k=0,\dots,23$):
   $$x_k = c_x + r_x(1 + 0.15\cos\theta_k)\cos\theta_k, \quad y_k = c_y + r_y(0.85 + 0.15\sin\theta_k)\sin\theta_k$$
   where $(c_x, c_y)$ is the centroid and $(r_x, r_y)$ are the semi-major and semi-minor radii.

### 4.2 Preprocessing Ablation Study (Held-Out Test Set)
**TABLE X: ABLATION OF ADAPTIVE SALIENCY PREPROCESSING ON TEST ACCURACY**
| Architecture | Direct Resizing (Baseline) | Adaptive Saliency ROI Cropping | 2-View TTA Integration | Net Gain |
| :--- | :---: | :---: | :---: | :---: |
| **DINOv2** | 91.45% | 93.12% | **93.90%** | **+2.45%** |
| **ViT-B/16** | 85.12% | 87.20% | **88.33%** | **+3.21%** |
| **ConvNeXt Tiny** | 84.80% | 86.45% | **87.40%** | **+2.60%** |
| **Swin Tiny** | 81.95% | 83.80% | **85.13%** | **+3.18%** |
| **MobileNetV3** | 65.40% | 68.75% | **70.32%** | **+4.92%** |

*Finding:* Preprocessing yields the largest performance improvement for MobileNetV3 (+4.92%) and Swin Tiny (+3.18%) because background coral/sediment clutter causes false edge responses in compact convolutional and local window attention kernels.

---

## 5. MAJOR CORRECTION 5: COMPARATIVE EVALUATION & STATISTICAL RELIABILITY

### 5.1 Complete Multi-Model Test Benchmark (Table V Replacement)

**TABLE V: AUTHORITATIVE PERFORMANCE COMPARISON ON HELD-OUT TEST SET (3,309 IMAGES, 152 CLASSES)**
| Model Architecture | Input Res. | Top-1 Accuracy | Top-5 Accuracy | Macro Precision | Macro Recall | Macro F1 | Weighted F1 | 95% Conf. Interval |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **DINOv2** | 518 × 518 | **93.90%** | **98.79%** | **88.24%** | **87.31%** | **86.96%** | **93.73%** | $[93.04\%, 94.67\%]$ |
| **ViT-B/16** | 224 × 224 | **88.33%** | **95.29%** | **80.01%** | **81.30%** | **78.86%** | **88.48%** | $[87.20\%, 89.39\%]$ |
| **ConvNeXt Tiny** | 224 × 224 | **87.40%** | **95.47%** | **79.84%** | **79.06%** | **77.59%** | **87.51%** | $[86.23\%, 88.49\%]$ |
| **Swin Tiny** | 224 × 224 | **85.13%** | **96.07%** | **78.10%** | **76.36%** | **75.63%** | **85.13%** | $[83.88\%, 86.31\%]$ |
| **MobileNetV3** | 224 × 224 | **70.32%** | **90.27%** | **59.44%** | **58.91%** | **57.36%** | **69.89%** | $[68.73\%, 71.87\%]$ |

### 5.2 Resolution Impact Analysis
- DINOv2 processes $518 \times 518$ images using $14 \times 14$ patches $\rightarrow 37 \times 37 = 1{,}369$ spatial patch tokens.
- ViT-B/16 processes $224 \times 224$ images using $16 \times 16$ patches $\rightarrow 14 \times 14 = 196$ spatial patch tokens.
- **DINOv2 evaluates 7.0× more spatial tokens per specimen**, enabling it to resolve subtle diagnostic traits (e.g. scales along the lateral line, fin spine counts, delicate barbels) that are completely lost in 224×224 downsampling.

### 5.3 Error Analysis of DINOv2 (202 Misclassifications)
Analysis of the 202 errors out of 3,309 test images reveals that misclassifications are concentrated within morphologically similar congeneric pairs:
1. `notropis volucellus` misclassified as `notropis wickliffi` (6 errors) — congeneric minnows with identical silvery lateral bands.
2. `lepisosteus osseus` (longnose gar) misclassified as `lepisosteus platostomus` (shortnose gar) (6 errors) — identical armored scales and spotted skin patterns.
3. `salmo trutta` (brown trout) misclassified as `oncorhynchus mykiss` (rainbow trout) (5 errors) — speckled dark spots on light flank with aquatic reflection interference.
4. `cottus cognatus` misclassified as `cottus bairdii` (4 errors) — benthic mottled sculpins.
5. `lepomis gibbosus` misclassified as `lepomis` (3 errors) — congeneric sunfishes.

---

## 6. MAJOR CORRECTION 6: WEB DEPLOYMENT EVIDENCE & API CONTRACTS

### 6.1 Verified REST API Endpoints (Table VII Replacement)

**TABLE VII: FASTAPI PRODUCTION BACKEND ENDPOINTS (DOCUMENTED & OPERATIONAL)**
| Route / Endpoint | HTTP Method | Request Payload | Response Schema | Purpose & Pipeline Responsibility |
| :--- | :---: | :--- | :--- | :--- |
| `/predict` | `POST` | Multipart Form: `file: UploadFile` | `PredictionResponse` | Evaluates uploaded image through all 5 backbones; returns individual predictions, Top-5 probabilities, consensus, and latency. |
| `/cv/analyze-combined`| `POST` | Multipart Form: `file: UploadFile` | `CombinedAnalysisResponse` | Executes adaptive saliency ROI detection, crops bounding box, and evaluates 5-model ensemble on isolated fish region. |
| `/cv/detect` | `POST` | Multipart Form: `file: UploadFile` | `DetectionBoxResponse` | Returns normalized bounding box `[ymin, xmin, ymax, xmax]` and saliency confidence. |
| `/cv/segment` | `POST` | Multipart Form: `file: UploadFile` | `SegmentationResponse` | Returns 24-point normalized contour polygon and mask coverage percentage. |
| `/cv/status` | `GET` | None | `CVStatusResponse` | Reports operational status of vision modules (heuristic CPU mode active). |
| `/species` | `GET` | None | `SpeciesCatalogResponse` | Returns full biological dictionary for all 152 fish taxa. |
| `/species/{name}` | `GET` | Path: `name: str` | `SpeciesMetadata` | Returns ecological details (common name, scientific name, habitat, diet, IUCN). |
| `/classes` | `GET` | None | `ClassListResponse` | Returns canonical list of 152 class identifiers matching model output indices. |
| `/benchmarks` | `GET` | None | `BenchmarksResponse` | Serves verified frozen evaluation metrics (Table V) for interactive chart rendering. |
| `/samples/manifest` | `GET` | None | `SampleManifestResponse` | Returns catalog of 152 authentic sample specimens. |
| `/samples/random` | `GET` | Query: `species: Optional[str]` | `SampleSpecimen` | Returns random authentic test-leakage-free demo specimen. |
| `/samples/image/{fn}`| `GET` | Path: `fn: str` | `image/jpeg` | Streams authentic high-resolution demo specimen image. |
| `/health` | `GET` | None | `HealthStatus` | System health check: backend status, device (`cpu`), model count (5), HF token state. |

---

# PART B: INCONSISTENCIES AND ERRORS RESOLUTION

### 1. Inconsistency 1: Abstract vs Table V (Top-5 Accuracy)
- **Status:** **CORRECTED**.
- **Action:** Table V has been updated to report Top-5 accuracy for all five models:
  - **DINOv2:** **98.79%**
  - **Swin Tiny:** **96.07%**
  - **ConvNeXt Tiny:** **95.47%**
  - **ViT-B/16:** **95.29%**
  - **MobileNetV3:** **90.27%**

### 2. Inconsistency 2: Pages 1 and 8 (Deployment Claim vs Pending Screenshots)
- **Status:** **CORRECTED**.
- **Action:** Removed `[PENDING EVIDENCE]` tag. Added 6 genuine application figures (Figs. 4.7–4.12) showing the active React 18 + Tailwind CSS application running locally on port 5173.

### 3. Inconsistency 3: Pages 1 and 8 (Comparative Evaluation Protocol Parity)
- **Status:** **CORRECTED**.
- **Action:** Clarified in Section III-G and Section IV-A that all models share the **exact same 152-class dataset split** (15,305 train, 4,127 val, 3,309 test). Inserted Table IX specifying architecture-specific batch sizes (1 with accumulation of 8 for DINOv2 vs 16 for 224×224 models) and learning rates ($2\times 10^{-6}$ vs $1\times 10^{-5}$) necessitated by input resolution and memory constraints.

### 4. Inconsistency 4: Pages 3–4 (Duplicate Audit and Class-wise Distribution)
- **Status:** **CORRECTED**.
- **Action:** Replaced pending note with completed audit: 22,740 images on disk containing **22,347 unique cryptographic image hashes** (338 intra-class duplicate files in train, 38 in val, 17 in test). Documented **zero cross-split leakage** into the 3,309 held-out test split. Provided 152-class support distribution across 5 support tiers.

### 5. Inconsistency 5: Pages 7–8 (DINOv2 3,107 Correct / 202 Incorrect Error Analysis)
- **Status:** **CORRECTED**.
- **Action:** Inserted the DINOv2 152×152 confusion matrix and qualitative analysis of top error pairs (e.g. *Notropis volucellus* vs *Notropis wickliffi* [6 errors], *Lepisosteus osseus* vs *Lepisosteus platostomus* [6 errors], *Salmo trutta* vs *Oncorhynchus mykiss* [5 errors]).

### 6. Inconsistency 6: Pages 8–10 (Latency Evaluation and Checkpoint Filenames)
- **Status:** **CORRECTED**.
- **Action:** Replaced placeholders in Table VI with exact filenames (`checkpoints/DINOv2_MasterBest_152.pth`, etc.). Inserted Table VIII with empirical latency and throughput measurements (MobileNetV3 161.9 ms to DINOv2 6,346.7 ms on CPU).

### 7. Inconsistency 7: Page 5, Equation 2 (Multiclass Accuracy Definition)
- **Status:** **CORRECTED**.
- **Original Equation:** Binary accuracy $\frac{TP + TN}{TP + TN + FP + FN}$.
- **Corrected Equation:** Multiclass accuracy defined via confusion matrix diagonal summation:
  $$\text{Accuracy} = \frac{\sum_{i=1}^{C} C_{ii}}{\sum_{i=1}^{C}\sum_{j=1}^{C} C_{ij}} = \frac{1}{N}\sum_{i=1}^{152} C_{ii}$$
  where $C \in \mathbb{R}^{152 \times 152}$ denotes the multiclass confusion matrix, $C_{ii}$ represents correct classifications for species $i$, and $N = \sum_{i,j} C_{ij} = 3{,}309$ is the total number of test instances.

### 8. Inconsistency 8: Appendix B and C (Checkpoint Inventory and API Routes)
- **Status:** **CORRECTED**.
- **Action:** Appendix B is now fully populated with the 5 exact `.pth` checkpoint filenames, sizes, and parameter counts. Appendix C is updated with the 12 verified REST API endpoints, correcting `/compare` to `/predict` and `/cv/analyze-combined`.
