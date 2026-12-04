import unittest
import numpy as np
from fiber_fusion.core import (gaussian_pyramid, laplacian_pyramid,
    fuse_pyramids_multi, reconstruct_from_pyramid)

class FusionTests(unittest.TestCase):
    def test_float_pyramid_reconstruction(self):
        image = np.random.default_rng(42).uniform(0, 255, (65, 79, 3)).astype(np.float32)
        pyramid = laplacian_pyramid(gaussian_pyramid(image))
        np.testing.assert_allclose(reconstruct_from_pyramid(pyramid), image, atol=3e-5)

    def test_flat_images_keep_brightness(self):
        images = [np.full((64, 64, 3), v, np.uint8) for v in (80, 160)]
        pyramids = [laplacian_pyramid(gaussian_pyramid(im)) for im in images]
        result = reconstruct_from_pyramid(fuse_pyramids_multi(pyramids))
        np.testing.assert_allclose(result, 120, atol=1e-4)

    def test_identical_image_identity(self):
        image = np.random.default_rng(7).integers(0, 256, (65, 79, 3), dtype=np.uint8)
        pyramid = laplacian_pyramid(gaussian_pyramid(image))
        result = reconstruct_from_pyramid(fuse_pyramids_multi([pyramid, pyramid]))
        np.testing.assert_allclose(result, image, atol=1e-3)

if __name__ == '__main__':
    unittest.main()
