"""
Test sample endpoints integration and real inference on sample data
"""
import os
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

from io import BytesIO
from fastapi.testclient import TestClient
from backend.main import app

def main():
    client = TestClient(app)

    # 1. Manifest
    res = client.get("/api/samples/manifest")
    assert res.status_code == 200, f"Status {res.status_code}"
    data = res.json()
    print("Total samples returned:", data["total"])
    assert data["total"] == 600, f"Expected 600, got {data['total']}"
    first_sample = data["samples"][0]
    print("First sample id:", first_sample["id"])
    print("First sample filename:", first_sample["filename"])
    print("First sample class_name:", first_sample["class_name"])

    # 2. Random sample
    res_rand = client.get("/api/samples/random")
    assert res_rand.status_code == 200
    rand_sample = res_rand.json()
    print("Random sample drawn:", rand_sample["id"], rand_sample["scientific_name"])

    # 3. Image retrieval
    res_img = client.get(f"/api/samples/image/{first_sample['filename']}")
    assert res_img.status_code == 200, f"Image status {res_img.status_code}"
    assert len(res_img.content) == first_sample["file_size_bytes"]
    print("Image fetched successfully! Byte size:", len(res_img.content))

    # 4. Predict endpoint on the fetched sample image
    predict_res = client.post(
        "/api/predict?model=dinov2",
        files={"file": ("sample.jpg", BytesIO(res_img.content), "image/jpeg")}
    )
    print("Predict status:", predict_res.status_code)
    assert predict_res.status_code == 200
    pred_json = predict_res.json()
    print("Prediction result for DINOv2 on", first_sample["filename"])
    print("  Predicted:", pred_json["results"][0]["prediction"])
    print("  Confidence:", round(pred_json["results"][0]["confidence"], 2), "%")
    print("  Top-3:", [(t["species"], round(t["confidence"], 1)) for t in pred_json["results"][0]["top5"][:3]])
    print("ALL SAMPLE ENDPOINTS AND REAL INFERENCE TEST PASSED!")

if __name__ == "__main__":
    main()
