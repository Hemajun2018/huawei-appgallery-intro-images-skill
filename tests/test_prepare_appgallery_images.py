from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "huawei-appgallery-intro-images" / "scripts" / "prepare_appgallery_images.py"


class PrepareAppGalleryImagesTest(unittest.TestCase):
    def test_cover_normalizes_image_to_1080_by_1920(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source = tmp_path / "Feature Screen @2x.png"
            Image.new("RGB", (1600, 900), "#2563EB").save(source)

            output_dir = tmp_path / "out"
            result = subprocess.run(
                [
                    "python3",
                    str(SCRIPT),
                    "--output-dir",
                    str(output_dir),
                    "--prefix",
                    "intro",
                    str(source),
                ],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )

            generated = output_dir / "intro_01_feature-screen-2x.png"
            self.assertIn("OK", result.stdout)
            self.assertTrue(generated.exists())
            with Image.open(generated) as image:
                self.assertEqual(image.size, (1080, 1920))

    def test_contain_normalizes_image_to_1080_by_1920(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source = tmp_path / "Tall Screenshot.png"
            Image.new("RGBA", (900, 1600), (24, 120, 96, 180)).save(source)

            output_dir = tmp_path / "out"
            subprocess.run(
                [
                    "python3",
                    str(SCRIPT),
                    "--output-dir",
                    str(output_dir),
                    "--prefix",
                    "intro",
                    "--fit",
                    "contain",
                    "--background",
                    "#F8FAFC",
                    str(source),
                ],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )

            generated = output_dir / "intro_01_tall-screenshot.png"
            self.assertTrue(generated.exists())
            with Image.open(generated) as image:
                self.assertEqual(image.size, (1080, 1920))

    def test_rejects_invalid_target_size(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source = tmp_path / "source.png"
            Image.new("RGB", (100, 100), "#111827").save(source)

            result = subprocess.run(
                ["python3", str(SCRIPT), "--width", "0", str(source)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--width and --height must be positive integers", result.stdout)


if __name__ == "__main__":
    unittest.main()
