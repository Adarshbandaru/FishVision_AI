# Dataset Validation Report — FishVision India 200 (V2.2)

**Report Date:** 2026-11-19  
**Dataset Name:** FishVision India 200  
**Version:** V2.2 (Official Consolidated Release)  
**Taxonomic Coverage:** 200 Marine, Brackish, and Freshwater Indian Fish Taxa  

---

## 1. Dataset Partitioning and Balance

The FishVision India 200 dataset comprises **39,932 curated and audited images** structured across 200 taxonomic species classes.

### Summary Partition Metrics

| Split Partition | Image Count | Percentage (%) | Class Count | Distribution Regularity |
|---|---:|---:|---:|---|
| **Training** | 27,786 | 69.58% | 200 | ~139 images per class |
| **Validation** | 5,964 | 14.94% | 200 | ~30 images per class |
| **Held-Out Test** | 6,182 | 15.48% | 200 | ~31 images per class |
| **Total** | **39,932** | **100.00%** | **200** | **Exactly 200 images per class** |

> [!NOTE]
> Every individual species class has exactly 200 total images in the verified release (`v2_2_split_class_counts.csv`), ensuring a balanced training and evaluation benchmark without class imbalance artifacts.

---

## 2. Dataset Quality and De-Duplication Audit

A strict multi-stage audit was executed on the image dataset:
1. **Perceptual and Cryptographic Hashing:**
   - Both MD5 / SHA-256 exact bitwise hashing and dHash / pHash perceptual similarity hashing were conducted.
2. **Quarantined Conflicts:**
   - 68 cross-class duplicate conflicts were discovered and moved to a quarantine directory.
3. **Zero Active Duplicates:**
   - Zero active cross-class exact duplicates exist in the benchmark.
   - Zero cross-split duplicate leakage between Train, Validation, and Test sets.
   - Zero duplicate hashes within any single class.
4. **File Integrity:**
   - Zero unreadable or corrupted image files.
   - Zero missing image paths.

---

## 3. Class Index Mapping

The canonical 200-class index mapping (`data/india200_class_mapping.json`) follows strict alphabetical ordering of valid binomial scientific names:

- **Index 0:** `Abudefduf bengalensis` (Bengal sergeant)
- **Index 1:** `Abudefduf sexfasciatus` (Scissortail sergeant)
- **Index 2:** `Abudefduf sordidus` (Blackspot sergeant)
- **Index 3:** `Abudefduf vaigiensis` (Indo-Pacific sergeant)
- **Index 4:** `Acanthurus leucosternon` (Powder blue surgeonfish)
- ...
- **Index 197:** `Zebrasoma desjardinii` (Red Sea sailfin tang)
- **Index 198:** `Zebrasoma scopas` (Twotone tang)
- **Index 199:** `Zebrasoma xanthurum` (Yellowtail tang)

---

## 4. Input Resolution Standardization

In contrast to older iterations where DINOv2 operated at `518×518` while other architectures used `224×224`, the **V2.2 benchmark standardizes all six architectures on $224 \times 224$ pixels**. This allows direct, fair, compute-normalized comparisons across all backbone families.
