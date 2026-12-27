#!/usr/bin/env python3
"""Procedural, research-informed model of the human cochlea.

Generates ``cochlea.glb`` (one named mesh per anatomical structure) and a JSON
manifest (anchor points, parameters, derived metrics, provenance) consumed by
the web application.

Coordinate frame ("Otoverse Cochlear Frame", OCF), see docs/architecture.md:
  * units: millimetres
  * +z: along the modiolar axis, from base towards the apex/helicotrema
  * origin: on the modiolar axis, at the height of the basal-turn canal centre
  * angle 0 (the +x axis): the centre of the round window; the basal hook lies
    at negative angles, basal to it
  * angles increase counter-clockwise when looking down +z (from apex to base
    the spiral is seen clockwise). This is a right ear, see
    docs/science/research/ear-side.md; the app mirrors it for the left.
This follows the conventions of the consensus cochlear coordinate system
(Verbist et al., 2010: z through the modiolus, angular depth measured from the
round window) but the origin is our own choice.

glTF is Y-up, so OCF (x, y, z) is written as glTF (x, z, -y), a proper
rotation (no mirroring).

Cross-sections are defined in the meridional (radial / axial) plane, the plane
of a classic mid-modiolar section: ``u`` points radially away from the
modiolus, ``v`` points along +z.

Every parameter (``cochlea/params.py``) is tagged ``sourced``, ``qualitative`` or
``illustrative``, as defined in docs/science/cochlea-model.md (Parameters). Do
not present illustrative values as anatomy.

The model is split by structure into the ``cochlea`` package next to this script, each module
depending only on those above it:

  params    parameters and keyframes, each tagged sourced / qualitative / illustrative
  spiral    the lateral-wall spiral
  canal     cross-sections of the canal and its walls
  meshing   sweeping profiles into meshes, merging, surface relief
  organ     organ of Corti, tectorial membrane and the scala media round them
  core      modiolus, spiral ganglion and cochlear nerve
  capsule   otic capsule
  assemble  all structures, labels and section written to the GLB and manifest

The electrode arrays (``array_params``, ``array``) build on it, with an entry point and files of
their own: see generate_arrays.py.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cochlea.assemble import GENERATOR_VERSION, build  # noqa: E402

__all__ = ["GENERATOR_VERSION", "build", "main"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=Path("public/models/cochlea.glb"))
    parser.add_argument("--manifest", type=Path, default=Path("src/content/generated/cochlea-manifest.json"))
    args = parser.parse_args()
    manifest = build(args.out, args.manifest)
    print(f"wrote {args.out} ({manifest['asset']['bytes']} bytes) and {args.manifest}")
    for k, v in manifest["derived"].items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
