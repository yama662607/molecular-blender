"""Build an editable, heavy-atom B-DNA model along +X. Run with Blender."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import asset, bpy, collection, material, save, studio
from dna_display import add_space_filling

seq = os.environ.get("DNA_SEQUENCE", "").strip().upper()
bp = int(os.environ.get("DNA_BP", len(seq) or 42))
if bp < 2 or (seq and (bp != len(seq) or set(seq) - set("ACGT"))):
    raise ValueError(
        "DNA_SEQUENCE must be unambiguous 5′-ACGT-3′; DNA_BP must match its length"
    )
specified = bool(seq)
if not seq:
    motif = "CGCGAATTCGCG"  # documented illustrative sequence for length-only requests
    seq = (motif * ((bp + len(motif) - 1) // len(motif)))[:bp]

nick = int(os.environ["DNA_NICK_AFTER"]) if os.environ.get("DNA_NICK_AFTER") else None
options = ["--nick-after", str(nick)] if nick is not None else []
with tempfile.TemporaryDirectory() as temp:
    output = Path(temp) / "atoms.json"
    subprocess.run(
        [
            "uv",
            "run",
            str(Path(__file__).with_name("atomic_dna.py")),
            "--sequence",
            seq,
            "--output",
            str(output),
            *options,
        ],
        check=True,
    )
    model = json.loads(output.read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = f"Duplex • {bp} bp"
group = collection(f"B-DNA • {bp} bp • idealized")
strands = [
    ("A", "iris", (0.27, 0.13, 0.56), 0),
    ("B", "orchid", (0.65, 0.20, 0.46), bp - 1),
]
if nick is not None:
    strands = [
        ("A1", "rose", (0.96, 0.18, 0.36), 0),
        ("A2", "lilac", (0.58, 0.31, 0.98), nick),
        ("B", "linker gold", (0.97, 0.64, 0.19), bp - 1),
    ]
    group["nick_after"] = nick
for chain, label, rgb, first_bp in strands:
    atoms = [a for a in model["atoms"] if a["segment"] == chain]
    add_space_filling(
        group, f"5′ to 3′ • {chain}", atoms, material(f"Strand {chain} • {label}", rgb)
    )
    terminal = next(a for a in atoms if a["name"] == "O5'" and a["bp"] == first_bp)
    group[f"terminal_5prime_{chain}_nm"] = terminal["xyz_nm"]
group["rise_nm"] = model["rise_nm"]
group["bp_per_turn"] = model["bp_per_turn"]
group["base_pairs"] = bp
group["sequence_5to3_A"] = seq
group["sequence_source"] = (
    "user" if specified else "illustrative repeated 1BNA sequence"
)
group["coordinate_source"] = model["source"]
group["heavy_atoms"] = len(model["atoms"])
asset(
    group,
    "Canonical B-DNA heavy-atom model. Both antiparallel chains at van der Waals radii.",
)
length = (bp - 1) * model["rise_nm"]
studio(max(length * 1.18 + 1.1, 6), (length / 2, 0, 0), (0.12, -1, 0.40), False)
save(f"Nicked-{nick}-{bp}bp" if nick is not None else f"Duplex-{bp}bp")
