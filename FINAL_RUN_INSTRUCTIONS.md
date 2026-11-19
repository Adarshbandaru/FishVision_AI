# Final Run Instructions — FishVision AI V2.2

**Application Target:** FishVision AI V2.2 (FishVision India 200)  
**Location:** `c:\Users\adars\Downloads\FishVision_V2_App\FishVision_V2_App`  

---

## 1. Quick Start (Standard Execution)

The application includes automated launch scripts for Windows:

### Option A: Launch Complete Stack (Backend + Frontend)
Double-click `run.bat` in the project root or run from PowerShell:
```powershell
Set-Location "c:\Users\adars\Downloads\FishVision_V2_App\FishVision_V2_App"
.\run.bat
```
This starts:
- **FastAPI Backend Server:** `http://127.0.0.1:8000`
- **React Frontend Dev Server:** `http://127.0.0.1:5173`
- Opens the browser automatically to the dashboard.

### Option B: Stopping the Application
To gracefully terminate both frontend and backend processes:
```powershell
.\stop.bat
```

---

## 2. Manual Component Execution

If you prefer to run services in separate terminal windows:

### Terminal 1: Backend Server (FastAPI)
```powershell
Set-Location "c:\Users\adars\Downloads\FishVision_V2_App\FishVision_V2_App"
.\.venv\Scripts\Activate.ps1
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```
Interactive Swagger API documentation is available at: `http://127.0.0.1:8000/docs`

### Terminal 2: Frontend Server (Vite + React)
```powershell
Set-Location "c:\Users\adars\Downloads\FishVision_V2_App\FishVision_V2_App\frontend"
npm run dev
```
Access the application at: `http://127.0.0.1:5173`

---

## 3. Production Build Validation

To verify the production build of the frontend:
```powershell
Set-Location "c:\Users\adars\Downloads\FishVision_V2_App\FishVision_V2_App\frontend"
npm run build
```
This generates the optimized production bundle in `frontend/dist/`.

---

## 4. Checkpoint Deployment Procedure

When the 200-class fine-tuned model checkpoints are ready:
1. Place the `.pt` or `.pth` files into the `checkpoints/` directory with the following names:
   - `checkpoints/best_dinov2_india200.pt`
   - `checkpoints/best_vitb16_india200.pt`
   - `checkpoints/best_swin_tiny_india200.pt`
   - `checkpoints/best_convnext_tiny_india200.pt`
   - `checkpoints/best_efficientnetv2_b0_india200.pt`
   - `checkpoints/best_mobilenetv3_large_india200.pt`
2. Update `models/model_config.json`:
   - Set `"checkpoints_available": true`
3. Restart the backend service. The application will instantly enable full 6-model live inference.
