"""Save fusion results, pyramid visualizations and measured metrics."""
import json
from pathlib import Path
import cv2
import numpy as np
from .core import (gaussian_pyramid, laplacian_pyramid, fuse_pyramids_multi,
                   reconstruct_from_pyramid, compute_spatial_frequency, compute_entropy)
from .io import save_image


def run(images, output, *, levels=4, gamma=2.0, sigma=2.0, demo=False):
    if len(images) < 2 or any(im.shape != images[0].shape for im in images):
        raise ValueError("至少需要两张尺寸相同的图片")
    if min(images[0].shape[:2]) < 2:
        raise ValueError("图片宽高必须至少为 2")
    if not isinstance(levels, int) or not 1 <= levels <= min(images[0].shape[:2]).bit_length():
        raise ValueError("层数超出图片尺寸允许范围")
    if not np.isfinite(gamma) or not 0 < gamma <= 4:
        raise ValueError("gamma 必须在 (0, 4] 内")
    if not np.isfinite(sigma) or not 0 <= sigma <= 20:
        raise ValueError("sigma 必须在 [0, 20] 内")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    gaussians = [gaussian_pyramid(im, levels) for im in images]
    laplacians = [laplacian_pyramid(g) for g in gaussians]
    fused = fuse_pyramids_multi(laplacians, gamma=gamma, sigma=sigma)
    as_uint8 = lambda im: np.rint(np.clip(im, 0, 255)).astype(np.uint8)
    results = {
        "average": as_uint8(np.mean(images, axis=0)),
        "baseline": as_uint8(reconstruct_from_pyramid(fuse_pyramids_multi(
            laplacians, ksize=3, gamma=1.0, sigma=0))),
        "fused": as_uint8(reconstruct_from_pyramid(fused)),
    }
    metrics = {}
    for name, image in results.items():
        save_image(output / f"{name}.png", image)
        metrics[name] = {"sf": float(compute_spatial_frequency(image)),
                         "entropy": float(compute_entropy(image))}
    sources = []
    for i, image in enumerate(images):
        name = f"source_{i}.png"
        save_image(output / name, image)
        sources.append(name)
    pyramid_files = {"gaussian": [], "laplacian": [], "fused_laplacian": []}
    for kind, pyramid in [("gaussian", gaussians[0]), ("laplacian", laplacians[0]),
                          ("fused_laplacian", fused)]:
        for level, layer in enumerate(pyramid):
            name = f"{kind}_{level}.png"
            display = layer if kind == "gaussian" else cv2.normalize(layer, None, 0, 255, cv2.NORM_MINMAX)
            save_image(output / name, as_uint8(display))
            pyramid_files[kind].append(name)
    report = {"demo": demo, "num_images": len(images), "shape": list(images[0].shape),
              "parameters": {"levels": levels, "gamma": gamma, "sigma": sigma, "ksize": 5},
              "metrics": metrics, "sources": sources, "pyramids": pyramid_files}
    (output / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    return report
