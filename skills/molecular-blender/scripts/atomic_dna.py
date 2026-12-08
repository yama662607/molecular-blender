# /// script
# requires-python = ">=3.10"
# dependencies = ["openbabel-wheel==3.1.1.23"]
# ///
"""Generate a canonical B-DNA heavy-atom model in nm. Strand A is input 5′ to 3′."""

import argparse
import json
from pathlib import Path


# van der Waals radii (nm), Bondi, J. Phys. Chem. 68, 441 (1964).
RADII = {6: ("C", 0.170), 7: ("N", 0.155), 8: ("O", 0.152), 15: ("P", 0.180)}


def coordinates(sequence, nick_after=None):
    from openbabel import openbabel as ob

    seq = sequence.upper()
    if len(seq) < 2 or set(seq) - set("ACGT"):
        raise ValueError("Specify at least two unambiguous DNA bases (A, C, G, T)")
    if nick_after is not None and not 0 < nick_after < len(seq):
        raise ValueError("Place the nick between two residues on strand A")
    conv = ob.OBConversion()
    conv.SetInFormat("fasta")
    conv.AddOption("t", conv.INOPTIONS, "10.5")
    molecule = ob.OBMol()
    if not conv.ReadString(molecule, f">DNA\n{seq}\n"):
        raise ValueError("Open Babel could not construct the duplex")
    # FASTA supplies residue/chain labels. Prevent PDB-style reperception.
    molecule.SetChainsPerceived(True)
    atoms = []
    sugars = {}
    for residue in ob.OBResidueIter(molecule):
        chain = residue.GetChain()
        bp = residue.GetNum() - 1 if chain == "A" else len(seq) - residue.GetNum()
        base = residue.GetName().strip().removeprefix("D")
        expected = (
            seq[bp]
            if chain == "A"
            else seq[bp].translate(str.maketrans("ACGT", "TGCA"))
        )
        if chain not in ("A", "B") or base != expected:
            raise ValueError(
                "Unexpected chain registration from the coordinate builder"
            )
        for atom in ob.OBResidueAtomIter(residue):
            if atom.GetAtomicNum() == 1:
                continue
            element, radius = RADII[atom.GetAtomicNum()]
            xyz = [v / 10 for v in (atom.GetX(), atom.GetY(), atom.GetZ())]
            name = residue.GetAtomID(atom).strip()
            # Generic 5′-OH proxies for a pair of separately tethered receptors.
            # The phosphate linking A's two receptor segments would bridge the nick.
            if nick_after is not None and chain == "A" and bp in (0, nick_after):
                if name in ("P", "O1P", "O2P", "OP1", "OP2", "OXT"):
                    continue
            segment = (
                chain
                if nick_after is None or chain == "B"
                else ("A1" if bp < nick_after else "A2")
            )
            atoms.append(
                dict(
                    strand=chain,
                    segment=segment,
                    bp=bp,
                    base=base,
                    name=name,
                    element=element,
                    radius_nm=radius,
                    xyz_nm=xyz,
                )
            )
            if name == "C1'":
                sugars[chain, bp] = xyz[0]
    centers = [(sugars["A", i] + sugars["B", i]) / 2 for i in range(len(seq))]
    rise = (centers[-1] - centers[0]) / (len(seq) - 1)
    if not 0.33 < rise < 0.35:
        raise ValueError(f"Unexpected B-DNA rise: {rise} nm")
    for atom in atoms:
        atom["xyz_nm"][0] -= centers[0]
        atom["xyz_nm"] = [round(v, 6) for v in atom["xyz_nm"]]
    return dict(
        sequence=seq,
        nick_after=nick_after,
        rise_nm=round(rise, 6),
        bp_per_turn=10.5,
        source="Open Babel FASTA canonical B-DNA, heavy atoms; coordinates in nm",
        atoms=atoms,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sequence", required=True)
    parser.add_argument(
        "--nick-after",
        type=int,
        help="Split strand A after this many residues (5′-OH proxies)",
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(
        json.dumps(coordinates(args.sequence, args.nick_after), separators=(",", ":"))
    )
