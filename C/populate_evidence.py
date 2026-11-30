"""Populate Step 4 evidence CSVs (selected.csv, pairs.csv) and data_manifest.csv."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd


def main() -> None:
    base = Path(__file__).resolve().parent
    hl = pd.read_csv(base / "data" / "hard_labels.csv")
    sel = pd.read_csv(base / "outputs" / "blind_selected.csv").merge(hl, on="sample_id")
    pairs = pd.read_csv(base / "outputs" / "blind_top15_pairs.csv")

    # 1. evidence/selected.csv
    sel_out = pd.DataFrame(
        {
            "method": sel["method"],
            "rank": sel["rank"].astype(int),
            "sample_id": sel["sample_id"],
            "verified": sel["H2_ge3_occluded"].astype(str).str.lower(),
            "reference": sel["method"].map(
                {
                    "baseline": "evidence/grid_baseline.png",
                    "proposed": "evidence/grid_proposed.png",
                }
            ),
            "scene_id": sel["drive"],
        }
    )
    sel_out.to_csv(base / "evidence" / "selected.csv", index=False, encoding="utf-8")

    # 2. evidence/pairs.csv (verified visually on pairs_baseline.png & pairs_proposed.png)
    # Baseline Pair 15 (img-249 f214 vs img-252 f273) is 59 frames apart with shifted foreground.
    baseline_false_pairs = {("img-249", "img-252")}
    # Proposed Pair 1 (img-205 f169 vs img-207 f192) is 23 frames apart in the same roadwork corridor.
    proposed_true_pairs = {("img-205", "img-207")}

    pair_rows = []
    for _, row in pairs.iterrows():
        method = row["method"]
        key = (row["left_id"], row["right_id"])
        if method == "baseline":
            near_dup = "false" if key in baseline_false_pairs else "true"
            ref = "evidence/pairs_baseline.png"
        else:
            near_dup = "true" if key in proposed_true_pairs else "false"
            ref = "evidence/pairs_proposed.png"
        pair_rows.append(
            {
                "method": method,
                "left_id": row["left_id"],
                "right_id": row["right_id"],
                "near_duplicate": near_dup,
                "reference": ref,
            }
        )
    pd.DataFrame(pair_rows).to_csv(base / "evidence" / "pairs.csv", index=False, encoding="utf-8")

    # 3. data_manifest.csv (all 300 pool samples with exact SHA-256 checksums)
    manifest_rows = []
    for _, row in hl.sort_values("sample_id").iterrows():
        sid = row["sample_id"]
        img_path = base / "data" / "pool" / f"{sid}.png"
        sha256 = hashlib.sha256(img_path.read_bytes()).hexdigest()
        manifest_rows.append(
            {
                "sample_id": sid,
                "source_name": "KITTI Raw",
                "source_url": "https://www.cvlibs.net/datasets/kitti/raw_data.php",
                "source_version": "2011_09_26",
                "source_item_id": f"{row['drive']}/frame_{int(row['frame']):010d}",
                "access_date": "2026-11-30",
                "license_ref": "CC BY-NC-SA 3.0",
                "rights_status": "allowed",
                "approved_use": "lab",
                "rights_checked_on": "2026-11-30",
                "rights_checked_by": "2A202603305",
                "share_allowed": "yes",
                "transformations": "subset_pool_png",
                "checksum": sha256,
                "role": "pool",
                "group_id": row["drive"],
            }
        )
    pd.DataFrame(manifest_rows).to_csv(base / "data_manifest.csv", index=False, encoding="utf-8")
    print(f"Wrote selected.csv={len(sel_out)}, pairs.csv={len(pair_rows)}, data_manifest.csv={len(manifest_rows)}")


if __name__ == "__main__":
    main()
