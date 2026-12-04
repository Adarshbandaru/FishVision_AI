# FishVision India 200 V2.2 — Curated Sample Dataset

This directory contains a verified, curated test sample dataset for the **FishVision India 200 (V2.2)** fish species recognition system.

## Dataset Specification

- **Dataset Name:** FishVision India 200 (V2.2)
- **Source Repository:** `bandaruadarsh/FishVision-India-200-V2.2` (Private Dataset)
- **Source Split:** Official Held-Out Test Split (`test/`, 6,182 total frames)
- **Total Species Represented:** 200
- **Total Sample Images:** 600
- **Target Samples Per Species:** Exactly 3 valid test images per class
- **Classes Meeting Target:** 200 / 200 (100.0%)
- **Quarantined Conflicts:** Excluded all 68 cross-class duplicate candidates identified in data audits.

## Directory Structure

```
sample-data/
├── images/             # 600 authentic specimen images (3 per species)
├── manifest.json       # Structured metadata for all 600 specimens
└── README.md           # Dataset documentation and provenance
```

## Manifest Schema

Each entry in `manifest.json` contains:
- `sample_id`: Unique identifier formatted as `sample_{class_index:03d}_{1..3}`
- `filename`: Local filename inside `images/`
- `relative_image_path`: Relative path (`images/<filename>`)
- `class_index`: Official canonical class index (0 to 199)
- `scientific_name`: Canonical binomial nomenclature
- `common_name`: Official common name from verified species checklist (if available)
- `habitat`: Ecological habitat classification (if available)
- `source_split`: `"test"`
- `original_source_path`: Relative path within the official dataset archive
- `width`, `height`, `format`: Image dimensions and format
- `sha256`: Cryptographic SHA-256 hash of image bytes

## Integrity and Provenance Guarantees

1. **Held-Out Test Split Only:** All 600 images originate exclusively from the test split. Zero images from `train/` or `val/`.
2. **Strict Verification:** Every image was verified using PIL `Image.verify()` and `Image.open()`.
3. **No Duplicates:** Cryptographic SHA-256 deduplication guaranteed zero duplicate images.
4. **Canonical Index Order:** Class indices exactly mirror `data/india200_class_mapping.json`.
