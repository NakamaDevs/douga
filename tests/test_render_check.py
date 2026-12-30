"""Tests for eval/render_check.py. Run: python3 -m unittest discover -s tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))
import render_check  # noqa: E402


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


class ChromaLocationTag(unittest.TestCase):
    def test_same_pixels_with_different_tags_give_ssim_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            base, left, center = (Path(tmp) / f"{n}.mp4" for n in ("base", "left", "center"))
            ffmpeg("-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30:duration=1", "-pix_fmt", "yuv420p", "-c:v", "libx264", str(base))
            # The same encoded pictures. Only the chroma location tag changes.
            ffmpeg("-i", str(base), "-c", "copy", "-bsf:v", "h264_metadata=chroma_sample_loc_type=0", str(left))
            ffmpeg("-i", str(base), "-c", "copy", "-bsf:v", "h264_metadata=chroma_sample_loc_type=1", str(center))
            self.assertNotEqual(render_check.probe(left)["chroma_location"], render_check.probe(center)["chroma_location"])
            result = render_check.compare(left, center)
            self.assertEqual(result["identical_frames"], 30)
            self.assertEqual(result["ssim_min"], 1.0)
            self.assertEqual(result["ssim_mean"], 1.0)
            self.assertIsNone(result["psnr_min_db"])  # each frame is the same, so PSNR has no finite value
            self.assertTrue(result["chroma_location_differs"])


if __name__ == "__main__":
    unittest.main()
