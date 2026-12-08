"""Check saved DNA atom positions, physical radii and strand assignments in Blender."""

import os
from pathlib import Path
import sys

import bpy
import numpy as np

script = Path(__file__).resolve().parent
sys.path.insert(0, str(script))
from atomic_dna import RADII

group = next(g for g in bpy.data.collections if g.get("coordinate_source"))
objects = sorted(group.objects, key=lambda o: o.name)
positions = []
for obj in objects:
    mesh = obj.data
    coords = np.array([v.co[:] for v in mesh.vertices])
    scales = np.array([r.value for r in mesh.attributes["radius_nm"].data])
    assert len(coords) == obj["heavy_atoms"] == len(scales)
    assert np.isfinite(coords).all()
    assert all(
        any(abs(v - r) < 1e-6 for _, r in RADII.values()) for v in np.unique(scales)
    )
    np.testing.assert_allclose(
        np.linalg.svd(np.array(obj.matrix_world)[:3, :3], compute_uv=False),
        1,
        atol=1e-5,
    )
    positions.append(coords)
    assert any(
        n.bl_idname == "GeometryNodeInstanceOnPoints"
        for n in obj.modifiers[0].node_group.nodes
    )
if "1BNA" in group["coordinate_source"]:
    # Pairwise distances are invariant under the rigid rotation used for framing.
    path = Path(os.environ.get("MOLECULE_DATA", Path.cwd())) / "coordinates/1BNA.pdb"
    original = [
        tuple(float(s[i : i + 8]) / 10 for i in (30, 38, 46))
        for s in path.read_text().splitlines()
        if s.startswith("ATOM  ") and s[17:20].strip() in ("DA", "DT", "DG", "DC")
    ]
    xyz = np.concatenate(positions)
    assert xyz.shape == (486, 3) and len(original) == len(xyz)
    np.testing.assert_allclose(
        np.linalg.norm(xyz[:, None] - xyz, axis=2),
        np.linalg.norm(np.array(original)[:, None] - original, axis=2),
        atol=1e-5,
    )
else:
    import json
    import subprocess
    import tempfile

    seq = group["sequence_5to3_A"]
    nick = group.get("nick_after")
    extra = ["--nick-after", str(nick)] if nick is not None else []
    with tempfile.TemporaryDirectory() as temp:
        file = Path(temp) / "reference.json"
        subprocess.run(
            [
                "uv",
                "run",
                str(script / "atomic_dna.py"),
                "--sequence",
                seq,
                "--output",
                str(file),
                *extra,
            ],
            check=True,
        )
        reference = json.loads(file.read_text())
    segments = sorted(set(a["segment"] for a in reference["atoms"]))
    assert len(segments) == len(objects)
    for name, obj, coords in zip(segments, objects, positions):
        assert obj.name.endswith("• " + name)
        atoms = [a for a in reference["atoms"] if a["segment"] == name]
        np.testing.assert_allclose(
            coords, [a["xyz_nm"] for a in atoms], atol=1e-5, rtol=0
        )
        np.testing.assert_allclose(
            [r.value for r in obj.data.attributes["radius_nm"].data],
            [a["radius_nm"] for a in atoms],
            atol=1e-6,
        )
        first_bp = {"A": 0, "A1": 0, "A2": nick, "B": len(seq) - 1}[name]
        end = next(
            a["xyz_nm"] for a in atoms if a["name"] == "O5'" and a["bp"] == first_bp
        )
        np.testing.assert_allclose(
            group["terminal_5prime_" + name + "_nm"][:], end, atol=1e-5
        )
print(
    f"PASS: {group.name}, {len(objects)} strands, {sum(len(p) for p in positions)} heavy atoms, units nm."
)
