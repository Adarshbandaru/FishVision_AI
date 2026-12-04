"""
FishVision V2.2 — Comprehensive Backend API Integration Tests
Tests all required routes:
- /api/health & /health
- /api/models & /models
- /api/dataset/summary & /dataset/summary
- /api/species & /species
- /api/benchmark & /api/benchmarks
- /api/predict & /predict
"""

import sys
import json
import requests
from pathlib import Path

BASE_URL = "http://127.0.0.1:8000"
ROOT = Path(__file__).resolve().parents[1]

def main():
    print("=" * 70)
    print("FISHVISION V2.2 — API ENDPOINT INTEGRATION VERIFICATION")
    print("=" * 70)

    tests_passed = 0
    total_tests = 0

    def check(name, condition, extra=""):
        nonlocal tests_passed, total_tests
        total_tests += 1
        if condition:
            tests_passed += 1
            print(f"  [PASS] {name} {extra}")
        else:
            print(f"  [FAIL] {name} {extra}")

    # 1. /api/health & /health
    print("\n1. Testing Health Endpoints:")
    for path in ["/health", "/api/health"]:
        r = requests.get(f"{BASE_URL}{path}")
        check(f"GET {path} status code 200", r.status_code == 200)
        d = r.json()
        check(f"GET {path} version V2.2", d.get("version") == "V2.2")
        check(f"GET {path} 200 classes", d.get("num_classes") == 200)
        check(f"GET {path} checkpoints_available=True", d.get("checkpoints_available") is True)
        check(f"GET {path} 6 models configured", d.get("models") == 6)

    # 2. /api/models & /models
    print("\n2. Testing Models Endpoints:")
    for path in ["/models", "/api/models"]:
        r = requests.get(f"{BASE_URL}{path}")
        check(f"GET {path} status code 200", r.status_code == 200)
        d = r.json()
        models = d.get("models", [])
        check(f"GET {path} count==6", len(models) == 6)
        all_avail = all(m.get("available") is True for m in models)
        check(f"GET {path} all models available", all_avail)
        print(f"      Available models: {[m['name'] for m in models]}")

    # 3. /api/dataset/summary & /dataset/summary
    print("\n3. Testing Dataset Summary Endpoints:")
    for path in ["/dataset/summary", "/api/dataset/summary"]:
        r = requests.get(f"{BASE_URL}{path}")
        check(f"GET {path} status code 200", r.status_code == 200)
        d = r.json()
        check(f"GET {path} dataset name FishVision India 200", d.get("name") == "FishVision India 200")
        check(f"GET {path} num_classes==200", d.get("num_classes") == 200)
        check(f"GET {path} checkpoints_available=True", d.get("checkpoints_available") is True)

    # 4. /api/species & /species
    print("\n4. Testing Species Endpoints:")
    for path in ["/species", "/api/species"]:
        r = requests.get(f"{BASE_URL}{path}")
        check(f"GET {path} status code 200", r.status_code == 200)
        d = r.json()
        check(f"GET {path} species count==200", d.get("count") == 200)
        check(f"GET {path} catalog size==200", len(d.get("species", {})) == 200)

    # 5. /api/benchmark & /api/benchmarks & /benchmark & /benchmarks
    print("\n5. Testing Benchmark Endpoints:")
    for path in ["/benchmarks", "/benchmark", "/api/benchmarks", "/api/benchmark"]:
        r = requests.get(f"{BASE_URL}{path}")
        check(f"GET {path} status code 200", r.status_code == 200)
        d = r.json()
        check(f"GET {path} dataset name present", "dataset" in d and d["dataset"].get("name") == "FishVision India 200")

    # 6. /api/predict & /predict (Live Inference with Real Checkpoints)
    print("\n6. Testing Live Inference Prediction Endpoints:")
    sample_file = ROOT / "sample-data" / "images" / "Abudefduf_bengalensis_sample_1.jpg"
    if not sample_file.exists():
        sample_file = ROOT / "data" / "sample_images" / "sample_fish.jpg"
    assert sample_file.exists(), f"Sample image {sample_file} not found"

    for path in ["/predict", "/api/predict"]:
        with open(sample_file, "rb") as f:
            files = {"file": (sample_file.name, f, "image/jpeg")}
            r = requests.post(f"{BASE_URL}{path}", files=files)
        check(f"POST {path} status code 200", r.status_code == 200)
        d = r.json()
        results = d.get("results", [])
        check(f"POST {path} returned 6 model results", len(results) == 6)
        check(f"POST {path} consensus present", "consensus" in d)
        consensus = d.get("consensus", {})
        check(f"POST {path} consensus total_models==6", consensus.get("total_models") == 6)
        check(f"POST {path} consensus species non-empty", bool(consensus.get("species")))
        
        # Verify predictions
        for r_spec in results:
            top5 = r_spec.get("top5", [])
            check(f"  Model {r_spec['model']} has top5==5", len(top5) == 5)
            check(f"  Model {r_spec['model']} confidence > 0", r_spec["confidence"] > 0)

    print("\n" + "=" * 70)
    print(f"TEST RESULTS: {tests_passed} / {total_tests} CHECKS PASSED")
    print("=" * 70)
    if tests_passed == total_tests:
        print("[SUCCESS] ALL API ENDPOINTS FUNCTIONING PERFECTLY WITH REAL CHECKPOINTS!")
    else:
        print("[FAILURE] Some checks failed.")
        sys.exit(1)

if __name__ == "__main__":
    main()
