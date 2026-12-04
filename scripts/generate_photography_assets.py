"""Rebuild the real ring-photography example; no downloads are needed.

Source frames: Copyright 2015 Charles McGuinness, Apache-2.0.
This script creates resized views, crops and fusion derivatives; see
examples/photography/NOTICE.md and LICENSE-APACHE-2.0.txt for attribution.
"""
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

from fiber_fusion.io import load_images, save_image
from fiber_fusion.pipeline import run
from generate_readme_assets import panel_grid

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs/images/photography"
OUTPUT = ROOT / "outputs/readme-photography"
REVISION = "4159421da9503b6a75de1cc4003e6b9ebd3e5ee8"
# A shared region covering the rear ring and the foreground settings.
ROI = (294, 149, 300, 300)


def main():
    paths = [ROOT / "examples/photography" / f"step{i}.jpg" for i in range(6)]
    images = load_images(paths, resize=(768, 576))
    reference = cv2.cvtColor(images[2], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    registered, transforms = [], []
    for index, image in enumerate(images):
        warp = np.eye(2, 3, dtype=np.float32)
        if index == 2:
            score = 1.0
        else:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
            score, warp = cv2.findTransformECC(
                reference, gray, warp, cv2.MOTION_AFFINE,
                (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
        # Discard the 16-pixel perimeter to exclude warped boundary pixels.
        full = cv2.warpAffine(image, warp, (768, 576),
                             flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                             borderMode=cv2.BORDER_CONSTANT)
        valid = cv2.warpAffine(np.ones(image.shape[:2], dtype=np.uint8), warp, (768, 576),
                              flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP,
                              borderMode=cv2.BORDER_CONSTANT)
        if not np.all(valid[16:-16, 16:-16]):
            raise ValueError("Registration extends beyond the fixed common crop")
        prepared = full[16:-16, 16:-16].copy()
        save_image(ROOT / "examples/photography/aligned" / f"step{index}.png", prepared)
        registered.append(prepared)
        transforms.append({"file": paths[index].name, "ecc": float(score),
                           "inverse_map_affine": warp.tolist()})
    images = registered
    report = run(images, OUTPUT, levels=4, gamma=2.0, sigma=2.0, demo=False)
    def result(name):
        return cv2.imdecode(np.frombuffer((OUTPUT / name).read_bytes(), dtype=np.uint8), cv2.IMREAD_COLOR)
    methods = [("Average", result("average.png")), ("Baseline", result("baseline.png")),
               ("Fusion", result("fused.png"))]
    panels = [(f"Input {i + 1}", image) for i, image in enumerate(images)] + methods
    overview = panel_grid([(name, cv2.resize(image, (512, 378), interpolation=cv2.INTER_AREA))
                           for name, image in panels], 3,
                          "Ordinary photography: six-focus ring example",
                          "Six real photos, ECC aligned | processing 736 x 544 | levels=4, gamma=2, sigma=2",
                          "Photos: Charles McGuinness, Apache-2.0 | Resized, aligned, cropped and fused here.")
    save_image(ASSETS / "overview.png", overview)
    x, y, width, height = ROI
    detail = panel_grid([(name, image[y:y+height, x:x+width]) for name, image in panels], 3,
                        "Same-region detail: ring band and settings",
                        "Crop x=294, y=149, width=300, height=300 in the 736 x 544 aligned images",
                        "Photos: Charles McGuinness, Apache-2.0 | Identical crop; no extra enhancement.")
    save_image(ASSETS / "detail.png", detail)
    save_image(ASSETS / "fused.png", methods[-1][1])
    report["preprocessing"] = {"original_size": [1521, 1141], "resize": [768, 576],
                               "interpolation": "INTER_AREA", "registration": {"method": "ECC affine", "reference": "step2.jpg",
                                                "gaussian_filter_size": 5, "transforms": transforms},
                               "common_crop_xywh": [16, 16, 736, 544]}
    report["overview_panel_size"] = [512, 378]
    report["detail_crop_xywh"] = list(ROI)
    report["source"] = {"repository": "https://github.com/cmcguinness/focusstack",
                        "revision": REVISION, "author": "Charles McGuinness",
                        "copyright": "Copyright 2015 Charles McGuinness", "license": "Apache-2.0"}
    report["inputs"] = [{"file": path.relative_to(ROOT).as_posix(),
                         "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in paths]
    report["prepared_inputs"] = [{"file": f"examples/photography/aligned/step{i}.png",
                                  "sha256": hashlib.sha256((ROOT / f"examples/photography/aligned/step{i}.png").read_bytes()).hexdigest()} for i in range(6)]
    report["fused_png_sha256"] = hashlib.sha256((ASSETS / "fused.png").read_bytes()).hexdigest()
    (ASSETS / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(json.dumps(report["metrics"], indent=2))
    print("Photography figures regenerated in docs/images/photography/")


if __name__ == "__main__":
    main()
