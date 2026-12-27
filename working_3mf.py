"""Index the named hinge exports and build one editable P1S plate per design."""
import argparse
from pathlib import Path
import shutil
import sys

import trimesh
import yaml

from working_printed_pieces import describe, write_exports, digest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "components/print_profiles"))
from project_summary import SummaryPlate, publish_summary
from print_projects import slice_print_projects


def build_plate(root, folder, record):
    specs = record["printed_pieces"]
    settings = record["print_project"]
    book = record["assembly_book"]
    layout = yaml.safe_load((folder / "plates.yaml").read_bytes())
    contents = {p["role"]: p["quantity"] for p in specs}
    origins = layout["origins_mm"]
    if (contents != layout["plate_3dpr_contents"] or set(origins) != set(contents)
            or len(contents) != len(specs) or any(q != 1 for q in contents.values())):
        raise ValueError(f"Named plate does not match the printed pieces in {folder}")
    rows = describe(folder, specs)
    pieces, paths, slots = [], [], []
    for row, spec in zip(rows, specs, strict=True):
        role = row["role"]
        origin = list(origins[role])
        if len(origin) == 2:
            origin.append(0)
        mesh = trimesh.load_mesh(folder / f"{role}.stl")
        if abs(mesh.bounds[0, 2]) > .001 or origin[2] != 0:
            raise ValueError(f"Check print orientation of {folder}/{role}")
        pieces.append((role, mesh.apply_translation(origin)))
        leaf = folder / row["folder"]
        paths.append((leaf / "3dpr.stl").relative_to(root).as_posix())
        slots.append(spec["slot"])
        row.update(quantity=1, source=role, origin_mm=origin, slot=spec["slot"],
                   stl_sha256=digest(folder / f"{role}.stl"))
        leaf.mkdir(exist_ok=True)
        shutil.copyfile(folder / f"{role}.png", leaf / "3dpr.png")
        (leaf / "piece.yaml").write_text(yaml.safe_dump(row, sort_keys=False), encoding="utf-8")
    write_exports(folder, rows, {s["index"]: s["source"] for s in specs})
    for row in rows:
        leaf = folder / row["folder"]
        role = row["role"]
        notes = f"""# {row['name']} · Build notes

[Parent design and provenance](../README_AI.md) · [Print definition](../../../config/part_details/{folder.name}/working.yaml)

This AI-generated piece is a copy of [{role}.stl](../{role}.stl) in its original print orientation.
The stable index is {row['index']} within `{folder.name}`. Keep that index when editing the definition.
Run `python action_make_all.py` from the repository root to rebuild the [piece record](piece.yaml), print projects and guides.
Run `python working_3mf.py --slice` to check the P1S projects in Bambu Studio. Test physical fit before loading the hinge.
"""
        (leaf / "README_AI.md").write_text(notes, encoding="utf-8")
        with (leaf / "README.md").open("a", encoding="utf-8") as stream:
            stream.write(f"\n**{book['cover_title']}** · {settings['notes']}\n\n"
                         "[Assembly PDF](../assembly/assembly_instructions.pdf) · [AI build notes](README_AI.md)\n")
    return SummaryPlate(part_id=folder.name, name=book["cover_title"], pieces=pieces,
                        source_stls=paths, notes=settings["notes"], filaments=slots,
                        keep_layout=True, supports_enabled=settings["supports"],
                        pause_after_mm=book.get("pause_mm"))


def main(**kwargs):
    kwargs.setdefault("root", ROOT)
    kwargs.setdefault("slice_projects", False)
    kwargs.setdefault("template", "source_file/print_profiles/default.3mf")
    root = Path(kwargs["root"]).resolve()
    # Always include both plates, even when only one kit has been regenerated.
    ordered = {}
    for source in (root / "config/part_details").glob("oobb_part_hinge_*/working.yaml"):
        definition = yaml.safe_load(source.read_bytes())
        folder = root / "parts" / source.parent.name
        record = yaml.safe_load((folder / "working.yaml").read_bytes())
        for key in ("printed_pieces", "print_project", "hinge"):
            if definition[key] != record[key] or definition[key] != record["oobb_details"][key]:
                raise ValueError(f"Run populate and working_oomp for {folder.name} before printing")
        number = definition["print_project"]["catalogue_plate"]
        if number in ordered:
            raise ValueError(f"Duplicate plate {number}")
        ordered[number] = (folder, record)
    plates, indexes = [], []

    def publish(folder, batch, title):
        publish_summary(plates=batch, template=root / kwargs["template"], title=title,
                        repo_root=root, folder=folder, include_listing=False)
        indexes.append(folder / "plates.yaml")

    for number in range(1, len(ordered) + 1):
        folder, record = ordered[number]
        plate = build_plate(root, folder, record)
        publish(folder / "p1s", [plate], plate.name)
        plates.append(plate)
    publish(root / "output/main", plates, "OOBB concealed hinges")
    if kwargs["slice_projects"]:
        slice_print_projects(indexes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slice", action="store_true", help="Check every plate in Bambu Studio")
    main(slice_projects=parser.parse_args().slice)
