"""Generate visual grids and side-by-side pair comparison sheets for Step 4 review."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


def make_grid(base: Path, df_sub: pd.DataFrame, out_path: Path, title: str, font: ImageFont.ImageFont) -> None:
    cols, rows = 4, 5
    tw, th = 420, 127
    pad_x, pad_y, hdr, bar = 12, 12, 38, 26
    width = cols * tw + (cols + 1) * pad_x
    height = hdr + rows * (th + bar) + (rows + 1) * pad_y
    canvas = Image.new("RGB", (width, height), (245, 246, 248))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad_x, 12), title, fill=(20, 20, 20), font=font)

    for idx, (_, row) in enumerate(df_sub.sort_values("rank").iterrows()):
        c, rw = idx % cols, idx // cols
        x = pad_x + c * (tw + pad_x)
        y = hdr + pad_y + rw * (th + bar + pad_y)
        img_path = base / "data" / "pool" / f"{row['sample_id']}.png"
        img = Image.open(img_path).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(img, (x, y))

        h2 = str(row["H2_ge3_occluded"]).lower() == "true"
        bg = (22, 120, 60) if h2 else (140, 50, 40)
        draw.rectangle([x, y + th, x + tw, y + th + bar], fill=bg)
        drv = str(row["drive"]).replace("2011_09_26_", "")
        txt = f"#{int(row['rank'])} {row['sample_id']} | {drv} f{int(row['frame'])} | occ={int(row['n_occluded'])} H2={h2}"
        draw.text((x + 6, y + th + 6), txt, fill=(255, 255, 255), font=font)

    canvas.save(out_path)


def make_pairs_sheet(
    base: Path, df_sub: pd.DataFrame, out_path: Path, title: str, font: ImageFont.ImageFont, start_idx: int = 1
) -> None:
    tw, th = 480, 145
    pad, hdr, row_bar = 10, 34, 22
    width = 2 * tw + 3 * pad
    height = hdr + len(df_sub) * (th + row_bar + pad) + pad
    canvas = Image.new("RGB", (width, height), (245, 246, 248))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 10), title, fill=(20, 20, 20), font=font)

    for i, (_, row) in enumerate(df_sub.reset_index(drop=True).iterrows()):
        y = hdr + i * (th + row_bar + pad)
        ldrv = str(row["l_drive"]).replace("2011_09_26_", "")
        rdrv = str(row["r_drive"]).replace("2011_09_26_", "")
        header_txt = (
            f"Pair {start_idx + i}: {row['left_id']} ({ldrv} f{int(row['l_frame'])}) vs "
            f"{row['right_id']} ({rdrv} f{int(row['r_frame'])}) | sim={row['cosine_sim']:.4f}"
        )
        draw.rectangle([pad, y, width - pad, y + row_bar], fill=(40, 50, 70))
        draw.text((pad + 6, y + 4), header_txt, fill=(255, 255, 255), font=font)

        im_l = Image.open(base / "data" / "pool" / f"{row['left_id']}.png").convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        im_r = Image.open(base / "data" / "pool" / f"{row['right_id']}.png").convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im_l, (pad, y + row_bar))
        canvas.paste(im_r, (2 * pad + tw, y + row_bar))

    canvas.save(out_path)


def main() -> None:
    base = Path(__file__).resolve().parent
    ev = base / "evidence"
    ev.mkdir(parents=True, exist_ok=True)

    hl = pd.read_csv(base / "data" / "hard_labels.csv")
    sel = pd.read_csv(base / "outputs" / "blind_selected.csv").merge(hl, on="sample_id")
    pairs = pd.read_csv(base / "outputs" / "blind_top15_pairs.csv")
    pairs = pairs.merge(
        hl[["sample_id", "drive", "frame"]].rename(columns={"sample_id": "left_id", "drive": "l_drive", "frame": "l_frame"}),
        on="left_id",
    )
    pairs = pairs.merge(
        hl[["sample_id", "drive", "frame"]].rename(columns={"sample_id": "right_id", "drive": "r_drive", "frame": "r_frame"}),
        on="right_id",
    )

    font = ImageFont.load_default()
    make_grid(
        base,
        sel[sel["method"] == "baseline"],
        ev / "grid_baseline.png",
        "Baseline (Uncertainty-only, K=20) | Unique drives: 3/10 | H2_ge3_occluded: 14/20",
        font,
    )
    make_grid(
        base,
        sel[sel["method"] == "proposed"],
        ev / "grid_proposed.png",
        "Proposed (K-Means + Uncertainty, K=20) | Unique drives: 10/10 | H2_ge3_occluded: 10/20",
        font,
    )

    b_pairs = pairs[pairs["method"] == "baseline"]
    p_pairs = pairs[pairs["method"] == "proposed"]
    make_pairs_sheet(base, b_pairs, ev / "pairs_baseline.png", "Baseline Top-15 Highest Similarity Pairs", font, 1)
    make_pairs_sheet(base, p_pairs, ev / "pairs_proposed.png", "Proposed Top-15 Highest Similarity Pairs", font, 1)
    print("Generated grid_baseline.png, grid_proposed.png, pairs_baseline.png, pairs_proposed.png")


if __name__ == "__main__":
    main()
