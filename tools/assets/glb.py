"""Minimal, dependency-light glTF 2.0 binary (GLB) writer.

Only what the asset pipeline needs: indexed triangle meshes with POSITION,
NORMAL and TEXCOORD_0 attributes, one node per mesh, one PBR material per
mesh. Output is byte-for-byte deterministic for identical input.
"""

from __future__ import annotations

import json
import struct
from dataclasses import dataclass, field

import numpy as np

_FLOAT = 5126
_UINT32 = 5125
_ARRAY_BUFFER = 34962
_ELEMENT_ARRAY_BUFFER = 34963


@dataclass
class Mesh:
    name: str
    positions: np.ndarray  # (n, 3) float32, glTF frame (Y up), metres-free: units are mm
    normals: np.ndarray  # (n, 3) float32
    uvs: np.ndarray  # (n, 2) float32
    indices: np.ndarray  # (m,) uint32
    color: tuple[float, float, float, float] = (0.8, 0.8, 0.8, 1.0)
    extras: dict = field(default_factory=dict)


def _pad(data: bytes, pad_byte: bytes = b"\x00") -> bytes:
    return data + pad_byte * ((4 - len(data) % 4) % 4)


def write_glb(meshes: list[Mesh], asset_extras: dict | None = None, scene: str = "cochlea") -> bytes:
    buffer = bytearray()
    buffer_views: list[dict] = []
    accessors: list[dict] = []

    def add_view(data: bytes, target: int) -> int:
        offset = len(buffer)
        buffer.extend(_pad(data))
        buffer_views.append(
            {"buffer": 0, "byteOffset": offset, "byteLength": len(data), "target": target}
        )
        return len(buffer_views) - 1

    def add_accessor(array: np.ndarray, kind: str, component: int, target: int, bounds: bool) -> int:
        view = add_view(array.tobytes(), target)
        acc: dict = {
            "bufferView": view,
            "componentType": component,
            "count": int(array.shape[0]),
            "type": kind,
        }
        if bounds:
            acc["min"] = [float(v) for v in array.min(axis=0)]
            acc["max"] = [float(v) for v in array.max(axis=0)]
        accessors.append(acc)
        return len(accessors) - 1

    gltf_meshes, nodes, materials = [], [], []
    for i, mesh in enumerate(meshes):
        pos = np.ascontiguousarray(mesh.positions, dtype="<f4")
        nrm = np.ascontiguousarray(mesh.normals, dtype="<f4")
        uv = np.ascontiguousarray(mesh.uvs, dtype="<f4")
        idx = np.ascontiguousarray(mesh.indices, dtype="<u4")
        attributes = {
            "POSITION": add_accessor(pos, "VEC3", _FLOAT, _ARRAY_BUFFER, True),
            "NORMAL": add_accessor(nrm, "VEC3", _FLOAT, _ARRAY_BUFFER, False),
            "TEXCOORD_0": add_accessor(uv, "VEC2", _FLOAT, _ARRAY_BUFFER, False),
        }
        index_acc = add_accessor(idx.reshape(-1, 1), "SCALAR", _UINT32, _ELEMENT_ARRAY_BUFFER, False)
        accessors[index_acc]["min"] = [int(idx.min())]
        accessors[index_acc]["max"] = [int(idx.max())]
        materials.append(
            {
                "name": f"{mesh.name}-material",
                "pbrMetallicRoughness": {
                    "baseColorFactor": [float(c) for c in mesh.color],
                    "metallicFactor": 0.0,
                    "roughnessFactor": 0.6,
                },
                "doubleSided": True,
            }
        )
        gltf_meshes.append(
            {
                "name": mesh.name,
                "primitives": [{"attributes": attributes, "indices": index_acc, "material": i}],
            }
        )
        node: dict = {"name": mesh.name, "mesh": i}
        if mesh.extras:
            node["extras"] = mesh.extras
        nodes.append(node)

    document = {
        "asset": {"version": "2.0", "generator": "otoverse tools/assets"},
        "scene": 0,
        "scenes": [{"name": scene, "nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": gltf_meshes,
        "materials": materials,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(buffer)}],
    }
    if asset_extras:
        document["asset"]["extras"] = asset_extras

    json_chunk = _pad(json.dumps(document, separators=(",", ":"), sort_keys=True).encode(), b" ")
    bin_chunk = bytes(buffer)
    total = 12 + 8 + len(json_chunk) + 8 + len(bin_chunk)
    out = bytearray(struct.pack("<4sII", b"glTF", 2, total))
    out += struct.pack("<I4s", len(json_chunk), b"JSON") + json_chunk
    out += struct.pack("<I4s", len(bin_chunk), b"BIN\x00") + bin_chunk
    return bytes(out)


def read_glb(data: bytes) -> tuple[dict, bytes]:
    """Parse a GLB into (json document, binary chunk). Used by tests."""
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2 or length != len(data):
        raise ValueError("not a glTF 2.0 binary")
    json_len, json_type = struct.unpack_from("<I4s", data, 12)
    if json_type != b"JSON":
        raise ValueError("first chunk must be JSON")
    document = json.loads(data[20 : 20 + json_len])
    bin_offset = 20 + json_len
    bin_len, bin_type = struct.unpack_from("<I4s", data, bin_offset)
    if bin_type != b"BIN\x00":
        raise ValueError("second chunk must be BIN")
    return document, data[bin_offset + 8 : bin_offset + 8 + bin_len]


def read_accessor(document: dict, binary: bytes, index: int) -> np.ndarray:
    acc = document["accessors"][index]
    view = document["bufferViews"][acc["bufferView"]]
    dtype = {_FLOAT: "<f4", _UINT32: "<u4"}[acc["componentType"]]
    width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[acc["type"]]
    raw = binary[view["byteOffset"] : view["byteOffset"] + view["byteLength"]]
    return np.frombuffer(raw, dtype=dtype).reshape(acc["count"], width)
