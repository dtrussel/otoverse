"""Tests for the meshopt post-step (tools/assets/compress_glb.mjs). Run: npm run assets:test"""

import gzip
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_cochlea as gen  # noqa: E402
from glb import read_accessor, read_glb  # noqa: E402

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
COMMITTED = ROOT / "public/models/cochlea.glb"
# Spec #17 performance budget: the served model is at most 10 MB gzipped.
BUDGET_GZIP_BYTES = 10 * 1000 * 1000


def compress(src: Path, dst: Path, *extra: str) -> None:
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("node is required for the meshopt post-step")
    subprocess.run([node, str(TOOLS / "compress_glb.mjs"), *extra, str(src), str(dst)], check=True, cwd=ROOT)


def meshes(path: Path) -> dict[str, dict[str, np.ndarray]]:
    doc, binary = read_glb(path.read_bytes())
    out = {}
    for node in doc["nodes"]:
        prim = doc["meshes"][node["mesh"]]["primitives"][0]
        arrays = {k: read_accessor(doc, binary, a) for k, a in prim["attributes"].items()}
        arrays["indices"] = read_accessor(doc, binary, prim["indices"])
        out[node["name"]] = arrays
    return out


_TMP: tempfile.TemporaryDirectory | None = None


def setUpModule():
    # One generator run (the slow part) shared by every test in this module.
    global _TMP
    _TMP = tempfile.TemporaryDirectory()
    root = Path(_TMP.name)
    gen.build(root / "raw.glb", root / "m.json")
    compress(root / "raw.glb", root / "packed.glb")


def tearDownModule():
    if _TMP is not None:
        _TMP.cleanup()


class CompressionFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert _TMP is not None
        cls.dir = Path(_TMP.name)
        cls.raw, cls.packed = cls.dir / "raw.glb", cls.dir / "packed.glb"


class CompressGlbTest(CompressionFixture):
    def test_output_requires_meshopt_and_compresses_every_buffer_view(self):
        doc, _ = read_glb(self.packed.read_bytes())
        self.assertEqual(doc["extensionsRequired"], ["EXT_meshopt_compression"])
        for view in doc["bufferViews"]:
            ext = view["extensions"]["EXT_meshopt_compression"]
            # Required fields of the extension; loaders size their output from them.
            self.assertEqual(ext["count"] * ext["byteStride"], view["byteLength"])
            self.assertIn(ext["mode"], {"ATTRIBUTES", "INDICES"})
        self.assertTrue(doc["buffers"][1]["extensions"]["EXT_meshopt_compression"]["fallback"])
        self.assertLess(self.packed.stat().st_size, self.raw.stat().st_size)

    def test_compression_is_lossless_and_keeps_structure_names(self):
        restored = self.dir / "restored.glb"
        compress(self.packed, restored, "--decompress")
        before, after = meshes(self.raw), meshes(restored)
        self.assertEqual(set(after), set(before))
        for name, arrays in before.items():
            for key, array in arrays.items():
                np.testing.assert_array_equal(after[name][key], array, f"{name} {key}")

    def test_output_is_deterministic(self):
        again = self.dir / "again.glb"
        compress(self.raw, again)
        self.assertEqual(again.read_bytes(), self.packed.read_bytes())


class CommittedAssetTest(CompressionFixture):
    """The committed model is the generator output after the meshopt post-step of
    `npm run assets`; the staleness check compares the compressed bytes."""

    def test_committed_asset_matches_generator(self):
        self.assertTrue(
            COMMITTED.read_bytes() == self.packed.read_bytes(),
            "public/models/cochlea.glb is stale: run `npm run assets`",
        )

    def test_committed_asset_is_within_the_gzip_budget(self):
        size = len(gzip.compress(COMMITTED.read_bytes(), compresslevel=9, mtime=0))
        self.assertLessEqual(size, BUDGET_GZIP_BYTES, f"{size} bytes gzipped")


if __name__ == "__main__":
    unittest.main()
