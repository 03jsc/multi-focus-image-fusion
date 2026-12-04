"""Unicode-safe image I/O and explicitly requested synthetic demo inputs."""
from pathlib import Path
import cv2
import numpy as np


def load_images(paths, resize=None):
    if len(paths) < 2:
        raise ValueError("至少需要两张已配准的图片")
    if resize is not None and (len(resize) != 2 or min(resize) < 2):
        raise ValueError("缩放宽高必须至少为 2")
    images = []
    for path in paths:
        data = np.frombuffer(Path(path).read_bytes(), dtype=np.uint8)
        image = cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None
        if image is None:
            raise ValueError(f"无法解码图片: {path}")
        if resize is not None:
            image = cv2.resize(image, tuple(resize), interpolation=cv2.INTER_AREA)
        images.append(image)
    if any(im.shape != images[0].shape for im in images):
        raise ValueError("输入图片尺寸必须一致；请先配准和裁剪")
    return images


def save_image(path, image):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, data = cv2.imencode(path.suffix, image)
    if not ok:
        raise ValueError(f"无法编码图片: {path}")
    path.write_bytes(data.tobytes())


def demo_images():
    """Four synthetic focal bands; these are not microscopy measurements."""
    sharp = np.full((512, 512, 3), 35, np.uint8)
    rng = np.random.default_rng(42)
    for _ in range(100):
        start = tuple(int(v) for v in rng.integers(5, 507, 2))
        end = tuple(int(v) for v in rng.integers(5, 507, 2))
        color = int(rng.integers(100, 240))
        cv2.line(sharp, start, end, (color, color, color), 2)
    blurred = cv2.GaussianBlur(sharp, (21, 21), 5)
    images = []
    for i in range(4):
        image = blurred.copy()
        image[i*128:(i+1)*128] = sharp[i*128:(i+1)*128]
        images.append(image)
    return images
