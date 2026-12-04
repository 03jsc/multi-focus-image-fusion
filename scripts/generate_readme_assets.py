"""Rebuild README figures from the four bundled microscopy inputs.

Run after installing the project: python scripts/generate_readme_assets.py
Only labels, panel arrangement and a shared crop are added; image intensities
are not changed after the normal fusion pipeline.
"""
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

from fiber_fusion.io import load_images, save_image
from fiber_fusion.pipeline import run

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "images"
OUTPUT = ROOT / "outputs" / "readme"
# The same coordinates in every 512 x 512 processed image: x, y, width, height.
ROI = (128, 144, 192, 192)


def panel_grid(panels, columns, title, subtitle, footer):
    height, width = panels[0][1].shape[:2]
    margin, gap, label_height = 28, 20, 40
    rows = (len(panels) + columns - 1) // columns
    header = 100
    canvas = np.full((header + rows * (height + label_height + gap) + 52,
                      2 * margin + columns * width + (columns - 1) * gap, 3),
                     248, dtype=np.uint8)
    def text(value, x, y, scale=0.65, color=(55, 55, 55)):
        cv2.putText(canvas, value, (x, y), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, color, 1, cv2.LINE_AA)
    text(title, margin, 35, 0.85)
    text(subtitle, margin, 67, 0.58)
    for index, (label, image) in enumerate(panels):
        row, col = divmod(index, columns)
        x = margin + col * (width + gap)
        y = header + row * (height + label_height + gap)
        text(label, x, y + 25, 0.64)
        canvas[y + label_height:y + label_height + height, x:x + width] = image
    text(footer, margin, canvas.shape[0] - 23, 0.56)
    return canvas


def main():
    paths = [ROOT / "examples" / "fiber" / f"fiber{i}.bmp" for i in range(1, 5)]
    images = load_images(paths, resize=(512, 512))
    report = run(images, OUTPUT, levels=4, gamma=2.0, sigma=2.0, demo=False)
    def result(name):
        return cv2.imdecode(np.frombuffer((OUTPUT / name).read_bytes(), dtype=np.uint8), cv2.IMREAD_COLOR)
    average, fused = result("average.png"), result("fused.png")
    panels = [(f"Input {i + 1}", image) for i, image in enumerate(images)]
    panels += [("Simple average (4 inputs)", average), ("Pyramid fusion (4 inputs)", fused)]
    overview = panel_grid(panels, 3, "Multi-focus image fusion: inputs and reconstruction",
                          "Example: fiber microscopy | 512 x 512 | levels=4, gamma=2.0, sigma=2.0, ksize=5",
                          "All panels use the same display scale. No extra sharpening or contrast adjustment.")
    save_image(ASSETS / "fusion-overview.png", overview)
    x, y, width, height = ROI
    crops = [(label.replace("Simple average (4 inputs)", "Average").replace(
        "Pyramid fusion (4 inputs)", "Fusion"), image[y:y+height, x:x+width])
        for label, image in panels]
    closeup = panel_grid(crops, 3, "Same-region detail comparison",
                         "Crop x=128, y=144, width=192, height=192 (top-left origin)",
                         "Identical crop in every panel; displayed at native resolution.")
    save_image(ASSETS / "fusion-detail.png", closeup)
    save_image(ASSETS / "fused.png", fused)
    report["preprocessing"] = {"resize": [512, 512], "interpolation": "INTER_AREA", "registration": "none"}
    report["detail_crop_xywh"] = list(ROI)
    report["inputs"] = [{"file": str(path.relative_to(ROOT)).replace(chr(92), "/"),
                         "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in paths]
    report["fused_png_sha256"] = hashlib.sha256((ASSETS / "fused.png").read_bytes()).hexdigest()
    (ASSETS / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(json.dumps(report["metrics"], indent=2))
    print("README assets regenerated in docs/images/")


if __name__ == "__main__":
    main()
