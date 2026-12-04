import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
from fiber_fusion.io import demo_images, load_images, save_image
from fiber_fusion.pipeline import run
from fiber_fusion.web import create_app


class PipelineTests(unittest.TestCase):
    def test_demo_outputs_and_viewer(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "中文结果"
            report = run(demo_images(), output, demo=True)
            self.assertTrue(report["demo"])
            self.assertEqual(report["num_images"], 4)
            self.assertEqual(json.loads((output / "report.json").read_text(encoding="utf8")), report)
            self.assertTrue(all(np.isfinite(v) for m in report["metrics"].values() for v in m.values()))
            client = create_app(output).test_client()
            response = client.get("/")
            self.assertEqual(response.status_code, 200)
            self.assertIn("合成演示图", response.get_data(as_text=True))
            import re
            for url in re.findall(r'(?:src|href)="([^"]+)"', response.get_data(as_text=True)):
                with client.get(url) as asset:
                    self.assertEqual(asset.status_code, 200, url)
            self.assertEqual(client.get("/results/../outside.txt").status_code, 404)

    def test_unicode_image_roundtrip(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / f"纤维 {i}.png" for i in range(2)]
            image = np.full((21, 31, 3), 120, dtype=np.uint8)
            for path in paths:
                save_image(path, image)
            for actual in load_images(paths):
                np.testing.assert_array_equal(actual, image)
            for resized in load_images(paths, resize=(40, 30)):
                self.assertEqual(resized.shape, (30, 40, 3))

    def test_missing_input_does_not_become_demo(self):
        with self.assertRaises(FileNotFoundError):
            load_images(["/nonexistent-fiber-a.png", "/nonexistent-fiber-b.png"])

    def test_invalid_parameters_and_shape(self):
        image = np.zeros((32, 32, 3), dtype=np.uint8)
        with tempfile.TemporaryDirectory() as directory:
            for options in [{"gamma": float("nan")}, {"gamma": 0}, {"sigma": -1}, {"levels": 7}]:
                with self.subTest(options=options), self.assertRaises(ValueError):
                    run([image, image], directory, **options)
            with self.assertRaises(ValueError):
                run([image, image[:20]], directory)


if __name__ == "__main__":
    unittest.main()
