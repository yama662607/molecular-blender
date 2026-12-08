"""Display one point per DNA heavy atom, with shared van der Waals sphere geometry."""

from pathlib import Path
import math

import bpy

from atomic_dna import RADII


def add_space_filling(collection, name, atoms, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([a["xyz_nm"] for a in atoms], [], [])
    radii = mesh.attributes.new("radius_nm", "FLOAT", "POINT")
    radii.data.foreach_set("value", [a["radius_nm"] for a in atoms])
    indices = mesh.attributes.new("base_pair_index", "INT", "POINT")
    indices.data.foreach_set("value", [a["bp"] for a in atoms])
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    group = bpy.data.node_groups.new(name, "GeometryNodeTree")
    for direction in ("INPUT", "OUTPUT"):
        group.interface.new_socket(
            name="Geometry", in_out=direction, socket_type="NodeSocketGeometry"
        )
    nodes, links = group.nodes, group.links
    geometry = nodes.new("NodeGroupInput")
    sphere = nodes.new("GeometryNodeMeshIcoSphere")
    sphere.inputs["Radius"].default_value = 1
    sphere.inputs["Subdivisions"].default_value = 2
    smooth = nodes.new("GeometryNodeSetShadeSmooth")
    links.new(sphere.outputs["Mesh"], smooth.inputs["Geometry"])
    shade = nodes.new("GeometryNodeSetMaterial")
    shade.inputs["Material"].default_value = material
    links.new(smooth.outputs["Geometry"], shade.inputs["Geometry"])
    radius = nodes.new("GeometryNodeInputNamedAttribute")
    radius.data_type = "FLOAT"
    radius.inputs["Name"].default_value = "radius_nm"
    copies = nodes.new("GeometryNodeInstanceOnPoints")
    links.new(geometry.outputs["Geometry"], copies.inputs["Points"])
    links.new(shade.outputs["Geometry"], copies.inputs["Instance"])
    links.new(radius.outputs["Attribute"], copies.inputs["Scale"])
    links.new(
        copies.outputs["Instances"], nodes.new("NodeGroupOutput").inputs["Geometry"]
    )
    obj.modifiers.new("DNA atoms at physical radii", "NODES").node_group = group
    obj["heavy_atoms"] = len(atoms)
    return obj


def measured_dodecamer(path, group, materials):
    """Keep experimental geometry; rotate all chains as one rigid body for the camera."""
    chains = {"A": [], "B": []}
    radii = dict(RADII.values())
    angle = math.radians(57)
    for line in Path(path).read_text().splitlines():
        if not line.startswith("ATOM  ") or line[17:20].strip() not in (
            "DA",
            "DC",
            "DG",
            "DT",
        ):
            continue
        chain = line[21]
        number = int(line[22:26])
        elem = line[76:78].strip()
        if elem == "H":
            continue
        x, y, z = [float(line[i : i + 8]) / 10 for i in (30, 38, 46)]
        x, y, z = x - 1.47, y - 2.1, z - 0.88
        xyz = (
            x * math.cos(angle) + z * math.sin(angle),
            y,
            z * math.cos(angle) - x * math.sin(angle),
        )
        chains[chain].append(
            dict(
                xyz_nm=xyz,
                radius_nm=radii[elem],
                bp=number - 1 if chain == "A" else 24 - number,
            )
        )
    for chain, mat in zip("AB", materials):
        if {a["bp"] for a in chains[chain]} != set(range(12)):
            raise ValueError(f"Incomplete 1BNA DNA chain {chain}")
        add_space_filling(group, f"1BNA chain {chain}", chains[chain], mat)
