"""Blind sample selection script for Day 16 Track C (Active Learning).

Strictly blind to ground-truth labels: reads ONLY images in `data/pool/*.png`
and protocol settings in `submission.json`. Never reads `data/hard_labels.csv`
or `data/tracklets/`.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from sklearn.cluster import KMeans
import timm
import torch
from ultralytics import YOLO


# COCO class IDs corresponding to road users and vehicles in street scenes:
# 0: person, 1: bicycle, 2: car, 3: motorcycle, 5: bus, 6: train, 7: truck
TRAFFIC_COCO_CLASSES = [0, 1, 2, 3, 5, 6, 7]


def load_protocol(config_path: Path) -> tuple[int, int]:
    """Read budget K and random seed from submission.json."""
    with config_path.open("r", encoding="utf-8") as f:
        cfg = json.load(f)
    k = int(cfg["protocol"]["k"])
    seed = int(cfg["protocol"]["proposed"]["seed"])
    return k, seed


def extract_dinov2_embeddings(image_paths: list[Path], device: str) -> np.ndarray:
    """Extract L2-normalized DINOv2 image embeddings for all pool images."""
    model = timm.create_model("vit_small_patch14_dinov2.lvd142m", pretrained=True, num_classes=0)
    model = model.to(device).eval()
    data_cfg = timm.data.resolve_model_data_config(model)
    transform = timm.data.create_transform(**data_cfg, is_training=False)

    feats = []
    batch_tensors = []
    batch_size = 32

    with torch.inference_mode():
        for idx, path in enumerate(image_paths):
            img = Image.open(path).convert("RGB")
            batch_tensors.append(transform(img))
            if len(batch_tensors) == batch_size or idx == len(image_paths) - 1:
                batch = torch.stack(batch_tensors).to(device)
                emb = model(batch)
                emb = torch.nn.functional.normalize(emb, p=2, dim=1)
                feats.append(emb.cpu().numpy())
                batch_tensors.clear()

    return np.vstack(feats).astype(np.float32)


def compute_detection_uncertainty(image_paths: list[Path], device: str) -> tuple[np.ndarray, np.ndarray]:
    """Run pretrained YOLOv8n and compute total binary box entropy per image."""
    detector = YOLO("yolov8n.pt")
    raw_scores = np.zeros(len(image_paths), dtype=np.float32)
    box_counts = np.zeros(len(image_paths), dtype=np.int32)

    results = detector.predict(
        source=[str(p) for p in image_paths],
        conf=0.10,
        iou=0.50,
        classes=TRAFFIC_COCO_CLASSES,
        device=0 if device == "cuda" else "cpu",
        verbose=False,
        stream=True,
    )

    for i, res in enumerate(results):
        if res.boxes is None or len(res.boxes) == 0:
            continue
        confs = res.boxes.conf.detach().cpu().numpy().astype(np.float64)
        confs = np.clip(confs, 1e-6, 1.0 - 1e-6)
        entropies = -(confs * np.log(confs) + (1.0 - confs) * np.log(1.0 - confs))
        raw_scores[i] = float(entropies.sum())
        box_counts[i] = int(len(confs))

    max_val = float(raw_scores.max())
    norm_scores = raw_scores / max_val if max_val > 0 else raw_scores
    return norm_scores, box_counts


def select_baseline_uncertainty(scores: np.ndarray, k: int) -> list[int]:
    """Select Top-K indices by descending uncertainty score (deterministic)."""
    return np.argsort(-scores, kind="stable")[:k].tolist()


def select_proposed_cluster_uncertainty(
    embeddings: np.ndarray, scores: np.ndarray, k: int, seed: int
) -> tuple[list[int], np.ndarray]:
    """Cluster full pool into K clusters, pick highest-uncertainty image per cluster."""
    kmeans = KMeans(n_clusters=k, random_state=seed, n_init="auto")
    cluster_ids = kmeans.fit_predict(embeddings)

    chosen = []
    for c in range(k):
        members = np.where(cluster_ids == c)[0]
        # Deterministic tie-break using stable index order
        best_pos = int(np.argmax(scores[members]))
        chosen.append(int(members[best_pos]))

    chosen_sorted = sorted(chosen, key=lambda idx: (-float(scores[idx]), idx))
    return chosen_sorted, cluster_ids


def build_top_pairs(
    sample_ids: list[str], embeddings: np.ndarray, indices: list[int], method: str, top_n: int = 15
) -> pd.DataFrame:
    """List Top-N highest-cosine-similarity pairs within a selected K-image subset."""
    pairs = []
    for a_pos in range(len(indices)):
        for b_pos in range(a_pos + 1, len(indices)):
            i, j = indices[a_pos], indices[b_pos]
            sim = float(np.dot(embeddings[i], embeddings[j]))
            pairs.append(
                {
                    "method": method,
                    "left_id": sample_ids[i],
                    "right_id": sample_ids[j],
                    "cosine_sim": round(sim, 6),
                }
            )
    pairs.sort(key=lambda r: -r["cosine_sim"])
    return pd.DataFrame(pairs[:top_n])


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    pool_dir = base_dir / "data" / "pool"
    out_dir = base_dir / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    k, seed = load_protocol(base_dir / "submission.json")
    image_paths = sorted(pool_dir.glob("*.png"))
    sample_ids = [p.stem for p in image_paths]
    if not image_paths:
        raise FileNotFoundError(f"No PNG images found in {pool_dir}")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[Blind Mode] Found {len(image_paths)} images in {pool_dir}. Using device={device}, K={k}, seed={seed}")

    embeddings = extract_dinov2_embeddings(image_paths, device=device)
    uncertainty_scores, box_counts = compute_detection_uncertainty(image_paths, device=device)

    baseline_idx = select_baseline_uncertainty(uncertainty_scores, k=k)
    proposed_idx, cluster_ids = select_proposed_cluster_uncertainty(
        embeddings, uncertainty_scores, k=k, seed=seed
    )

    np.save(out_dir / "embeddings.npy", embeddings)
    pool_df = pd.DataFrame(
        {
            "sample_id": sample_ids,
            "uncertainty_score": np.round(uncertainty_scores, 6),
            "det_box_count": box_counts,
            "cluster_id": cluster_ids,
        }
    )
    pool_df.to_csv(out_dir / "blind_pool_scores.csv", index=False)

    sel_rows = []
    for method, idxs in [("baseline", baseline_idx), ("proposed", proposed_idx)]:
        for rank, idx in enumerate(idxs, start=1):
            sel_rows.append(
                {
                    "method": method,
                    "rank": rank,
                    "sample_id": sample_ids[idx],
                    "uncertainty_score": round(float(uncertainty_scores[idx]), 6),
                    "cluster_id": int(cluster_ids[idx]),
                }
            )
    sel_df = pd.DataFrame(sel_rows)
    sel_df.to_csv(out_dir / "blind_selected.csv", index=False)

    pairs_df = pd.concat(
        [
            build_top_pairs(sample_ids, embeddings, baseline_idx, "baseline", top_n=15),
            build_top_pairs(sample_ids, embeddings, proposed_idx, "proposed", top_n=15),
        ],
        ignore_index=True,
    )
    pairs_df.to_csv(out_dir / "blind_top15_pairs.csv", index=False)

    print("\n=== Baseline (Uncertainty-only) Top-20 IDs ===")
    print(", ".join(sample_ids[i] for i in baseline_idx))
    print("\n=== Proposed (K-Means + Uncertainty) Top-20 IDs ===")
    print(", ".join(sample_ids[i] for i in proposed_idx))
    overlap = len(set(baseline_idx) & set(proposed_idx))
    print(f"\nOverlap between Baseline and Proposed: {overlap}/{k}")
    print(f"Saved blind outputs to: {out_dir}")


if __name__ == "__main__":
    main()
