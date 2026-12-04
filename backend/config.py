import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent.parent
HF_TOKEN = os.getenv("HF_TOKEN", "")
HF_REPO_ID = os.getenv("HF_REPO_ID", "bandaruadarsh/FishVision-V2-Backup")
HF_DATASET_REPO_ID = os.getenv("HF_DATASET_REPO_ID", "bandaruadarsh/FishVision-India-200-V2.2")
DEVICE = "cpu"

_cfg_path = ROOT / "models" / "model_config.json"
if _cfg_path.exists():
    CONFIG = json.loads(_cfg_path.read_text(encoding="utf-8"))
else:
    CONFIG = {
        "version": "V2.2",
        "dataset": "FishVision India 200",
        "num_classes": 200,
        "models": [],
        "checkpoints_available": false
    }

# V2.2 Dataset Constants
DATASET_NAME = CONFIG.get("dataset", "FishVision India 200")
DATASET_VERSION = CONFIG.get("version", "V2.2")
NUM_CLASSES = CONFIG.get("num_classes", 200)
TOTAL_IMAGES = 39932
TRAIN_IMAGES = 27786
VAL_IMAGES = 5964
TEST_IMAGES = 6182
INPUT_RESOLUTION = "224x224"
