"""
FishVision V2.2 — Multi-Model Genuine Inference Verification Script
Tests all 6 models on authentic specimen images.
"""

import sys
import json
import time
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.config import CONFIG
from backend.model_service import predict_one, get_classes, get_models_availability

def main():
    print("=" * 70)
    print("FISHVISION V2.2 — 6-MODEL GENUINE INFERENCE VERIFICATION")
    print("=" * 70)

    classes = get_classes()
    print(f"Loaded canonical classes: {len(classes)} classes")
    print(f"Class 0:   {classes[0]}")
    print(f"Class 199: {classes[-1]}")
    assert len(classes) == 200, f"Expected 200 classes, got {len(classes)}"

    # Choose a test image
    test_image_path = ROOT / "data" / "demo_samples" / "acanthopagrus_australis_sample.jpg"
    if not test_image_path.exists():
        test_image_path = ROOT / "data" / "sample_images" / "sample_fish.jpg"

    print(f"\nTest Specimen Image: {test_image_path.name}")
    image = Image.open(test_image_path).convert("RGB")
    print(f"Image Dimensions: {image.size[0]}x{image.size[1]}")

    print("\n" + "-" * 70)
    print("MODEL AVAILABILITY AUDIT")
    print("-" * 70)
    avail = get_models_availability()
    for m in avail:
        print(f"  {m['name']:<18} | Available: {str(m['available']):<5} | Size: {m['size_mb']:>6.1f} MB | Arch: {m['architecture']}")

    print("\n" + "-" * 70)
    print("RUNNING INFERENCE ACROSS ALL 6 MODELS")
    print("-" * 70)

    all_results = []
    for spec in CONFIG["models"]:
        print(f"\n--- Testing {spec['name']} ({spec['architecture']}) ---")
        t0 = time.perf_counter()
        res = predict_one(image, spec, top_k=5)
        dt = (time.perf_counter() - t0) * 1000
        
        print(f"  Primary Prediction: {res['prediction']}")
        print(f"  Confidence:         {res['confidence']:.2f}%")
        print(f"  Latency:            {res['latency_ms']:.1f} ms (Total wall: {dt:.1f} ms)")
        print("  Top-5 Candidates:")
        for rank, cand in enumerate(res["top5"], 1):
            print(f"    {rank}. {cand['species']:<35} ({cand['confidence']:>6.2f}%)")
            # Verify candidate species is in canonical classes
            assert cand["species"] in classes, f"Invalid species candidate: {cand['species']}"
            assert 0.0 <= cand["confidence"] <= 100.0, f"Confidence out of bounds: {cand['confidence']}"

        all_results.append(res)

    print("\n" + "=" * 70)
    print("CONSENSUS & ENSEMBLE SUMMARY")
    print("=" * 70)
    from collections import Counter
    preds = [r["prediction"] for r in all_results]
    counts = Counter(preds)
    print(f"Predictions from 6 models: {preds}")
    print(f"Vote distribution: {dict(counts)}")
    top_species, top_count = counts.most_common(1)[0]
    agreement_pct = (top_count / len(all_results)) * 100
    print(f"Consensus Species:   {top_species}")
    print(f"Agreement:           {top_count}/{len(all_results)} ({agreement_pct:.1f}%)")

    # Save verification record
    out_path = ROOT / "audit_inference_evidence_v2_2.json"
    out_record = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "test_image": str(test_image_path.name),
        "dataset": "FishVision India 200",
        "num_classes": 200,
        "models_count": len(all_results),
        "results": all_results,
        "consensus": {
            "species": top_species,
            "agreement_count": top_count,
            "total_models": len(all_results),
            "agreement_pct": agreement_pct
        }
    }
    out_path.write_text(json.dumps(out_record, indent=2), encoding="utf-8")
    print(f"\nInference evidence logged to: {out_path}")

if __name__ == "__main__":
    main()
