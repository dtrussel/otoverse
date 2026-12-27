#!/usr/bin/env python3
"""Generic cochlear implant electrode arrays in the model's scala tympani.

Writes, for each array, ``<id>.glb`` (its body and one named mesh per contact) and
``<id>-manifest.json`` (contacts, anchors, parameters with provenance, derived metrics), in the
Otoverse Cochlear Frame of ``generate_cochlea.py``. The arrays are drawn in the generated cochlea, in
their final position, and are not drawings of a product.

The arrays live in ``cochlea/array.py``, their parameters in ``cochlea/array_params.py``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cochlea.array import ARRAYS, build_array  # noqa: E402

__all__ = ["ARRAYS", "build_array", "main"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--models", type=Path, default=Path("public/models"))
    parser.add_argument("--manifests", type=Path, default=Path("src/content/generated"))
    args = parser.parse_args()
    for array_id in ARRAYS:
        glb = args.models / f"{array_id}.glb"
        manifest = build_array(array_id, glb, args.manifests / f"{array_id}-manifest.json")
        print(f"wrote {glb} ({manifest['asset']['bytes']} bytes)")
        for k, v in manifest["derived"].items():
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
