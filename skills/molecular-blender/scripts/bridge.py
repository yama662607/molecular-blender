"""Assemble a same-scale illustrative bridge from two saved asset libraries."""

from pathlib import Path
import sys
import os
from math import atan2, cos, pi, radians, sin, tau
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import OUT, bpy, collection, material, object_in, save, studio, tube

catalog = Path(os.getenv("MOLECULE_LIBRARY", OUT))


def load_asset(file, name):
    with bpy.data.libraries.load(str(catalog / file), link=False) as (source, dest):
        if name not in source.collections:
            raise ValueError(f"{name} missing from {file}")
        dest.collections = [name]
    return dest.collections[0]


def place(parts, asset, name, xyz):
    o = object_in(parts, name)
    o.instance_type = "COLLECTION"
    o.instance_collection = asset
    o.empty_display_size = 0.4
    o.location = xyz
    return o


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Interfilament bridge • illustrative geometry"
filament = load_asset("Gliding.blend", "Microtubule • 13 protofilaments")
motor = load_asset("Gliding.blend", "Kinesin • anchored pair")
sequence = os.getenv("DNA_SEQUENCE", "").strip().upper()
bp = int(os.getenv("DNA_BP", len(sequence) or 42))
nick = int(os.environ["DNA_NICK_AFTER"]) if os.environ.get("DNA_NICK_AFTER") else None
file = f"Nicked-{nick}-{bp}bp.blend" if nick is not None else f"Duplex-{bp}bp.blend"
duplex = load_asset(file, f"B-DNA • {bp} bp • idealized")
if duplex.get("nick_after") != nick:
    raise ValueError("Mismatch between requested and saved DNA topology")
if sequence and duplex.get("sequence_5to3_A") != sequence:
    raise ValueError(
        "Rebuild Duplex with the requested DNA_SEQUENCE before assembling this bridge"
    )
length = (bp - 1) * duplex["rise_nm"]
spacing = length + 28
parts = collection("Assembly • local nanometre scale")
height = motor.get("axis_height_nm", 32.0)
if nick is not None:
    # Measure the loaded lattice before placing either wall. Keep the entire duplex
    # in the gap, including the arm extending past the second receptor's 5′.
    probe = place(parts, filament, "Lattice extent probe", (0, 0, 0))
    bpy.context.view_layer.update()
    dep = bpy.context.evaluated_depsgraph_get()
    ys = [
        (entry.matrix_world @ Vector(v)).y
        for entry in dep.object_instances
        if entry.object.type == "MESH"
        for v in entry.object.bound_box
    ]
    bpy.data.objects.remove(probe, do_unlink=True)
    radius = max(
        (v.co.y**2 + v.co.z**2) ** 0.5 + r.value
        for o in duplex.objects
        for v, r in zip(o.data.vertices, o.data.attributes["radius_nm"].data)
    )
    centers = [-max(ys) - radius - 0.25, -min(ys) + radius + 0.25]
    spacing = centers[1] - centers[0]
else:
    centers = [-spacing / 2, spacing / 2]
for y in centers:
    place(parts, filament, "Microtubule", (0, y, height))
    for x in (-24.6, 0, 24.6):
        place(
            parts,
            motor,
            "Surface-bound motor",
            Vector((x, y, 0)) + motor.instance_offset,
        )
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()


def facing_hit(x, z, sign):
    ok, point, *_ = scene.ray_cast(deps, Vector((x, 0, z)), Vector((0, sign, 0)))
    if not ok:
        raise ValueError("No facing surface at the requested DNA attachment")
    return point.copy()


hits = [facing_hit(2, height, sign) for sign in (-1, 1)]
gap = hits[1].y - hits[0].y
if nick is None:
    if gap < length:
        raise ValueError("Duplex is longer than the available gap")
    start_y = (hits[0].y + hits[1].y - length) / 2
    link = place(parts, duplex, "DNA bridge", (2, start_y, height))
    link.rotation_euler.z = pi / 2
    chains = ("A", "B")
else:
    link = place(
        parts,
        duplex,
        "Two receptors and a continuous linker",
        (2 - length / 2, 0, height),
    )
    chains = ("A1", "A2")
    v1, v2 = (Vector(duplex[f"terminal_5prime_{ch}_nm"]) for ch in chains)
    link.rotation_euler.x = -atan2(v2.z - v1.z, v2.y - v1.y)

bpy.context.view_layer.update()
connector = material("Terminal attachment • schematic", (0.56, 0.29, 0.49))
# For nicked DNA, ray-cast from the solvent toward each wall before the DNA
# instance is inserted in the evaluated scene, avoiding a hit on its own atoms.
link.hide_viewport = True
bpy.context.view_layer.update()
connections = []
for index, chain in enumerate(chains):
    terminal = duplex.get(f"terminal_5prime_{chain}_nm")
    if terminal is None:  # Old, curve-only duplex asset.
        pair = 0 if index == 0 else bp - 1
        angle = tau * pair / duplex["bp_per_turn"] + (radians(140) if index else 0)
        terminal = (duplex["rise_nm"] * pair, 0.9 * cos(angle), 0.9 * sin(angle))
    end = link.matrix_world @ Vector(terminal)
    hit = facing_hit(end.x, end.z, 2 * index - 1) if nick is not None else hits[index]
    connections.append((end.copy(), hit.copy()))
link.hide_viewport = False
for end, hit in connections:
    tube(parts, "Terminal attachment", [end, hit], 0.12, connector)
scene["Scope"] = (
    "5′ attachment proxies. Surface contact sites and terminal chemistry are illustrative."
)
scene["Facing surfaces at bridge axis (nm)"] = gap
studio(max(spacing + 46, 90), (2, 0, 30), (0.15, -0.48, 1))
save("Nicked-DNA-bridge" if nick is not None else "DNA-bridge")
print(
    f"Facing surface separation {gap:.2f} nm, duplex end-centre separation {length:.2f} nm"
)
