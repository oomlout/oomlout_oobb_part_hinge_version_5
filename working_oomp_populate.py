from copy import deepcopy
from pathlib import Path

import working_cad
from oomp_populate_helper import build_oomp_id, write_extras
from part_details import load_definitions


def get_hinge_pieces(**kwargs):
    """Permanent order within the parent. Each pair is two physical prints."""
    pieces = []
    pieces.append({"role": "frame_AB", "body": "AB", "side": "fork"})
    pieces.append({"role": "door_FG", "body": "FG", "side": "tongue"})
    pieces.append({"role": "arm_AC", "body": "AC", "side": "middle"})
    pieces.append({"role": "arm_BDE", "body": "BDE", "side": "middle"})
    pieces.append({"role": "arm_EF_top", "body": "EF", "side": "upper"})
    pieces.append({"role": "arm_EF_bottom", "body": "EF", "side": "lower"})
    pieces.append({"role": "arm_CDG_top", "body": "CDG", "side": "upper"})
    pieces.append({"role": "arm_CDG_bottom", "body": "CDG", "side": "lower"})
    for index, piece in enumerate(pieces, 1):
        piece["index"] = index
    return pieces


def get_opposed_pieces(**kwargs):
    pieces = []
    pieces.append({"index": 1, "role": "back_AB", "body": "AB"})
    pieces.append({"index": 2, "role": "door_FG", "body": "FG"})
    pieces.append({"index": 3, "role": "arm_AF", "body": "AF"})
    pieces.append({"index": 4, "role": "arm_BG", "body": "BG"})
    return pieces


def define_assembly_card_style(**kwargs):
    kwargs.setdefault("page_mm", [297, 210])
    kwargs.setdefault("margin_mm", 6)
    kwargs.setdefault("gutter_mm", 4)
    kwargs.setdefault("border_width_pt", 3)
    kwargs.setdefault("component_border_width_pt", 1.1)
    kwargs.setdefault("columns", 2)
    kwargs.setdefault("rows", 2)
    kwargs.setdefault("font_body_pt", 7)
    kwargs.setdefault("quantity_pt", 5.8)
    kwargs.setdefault("font_url_prefix_pt", 4.8)
    kwargs.setdefault("font_code_pt", 6.4)
    kwargs.setdefault("explode_factor", 1.35)
    return kwargs


def define_assembly_book(**kwargs):
    # Keep the sequence, evidence and fit data editable in each part definition.
    book = deepcopy(kwargs["source"]["hinge"]["assembly_book"])
    book["style"] = define_assembly_card_style()
    book["cover_title"] = kwargs["source"]["hinge"]["catalogue"]["label"]
    book["project_url"] = "https://github.com/oomlout/oomlout_oobb_part_hinge_version_5"
    book["viewer_start"] = "page-01"
    book["viewer_layout"] = "a4-landscape-four-step"
    book["summary_title"] = "Printed pieces"
    book["hardware_title"] = "Hardware"
    return book


def get_part(**kwargs):
    source = kwargs["source"]
    item_specific = kwargs.get("item_specific", source["taxonomy_4"])
    width = kwargs.get("width", source["width"])
    height = kwargs.get("height", source["height"])
    depth = kwargs.get("depth", source["depth"])  # Mounting plate thickness in mm.
    opposed = source["hinge"].get("mechanism") == "opposed_four_bar"
    pieces = get_opposed_pieces() if opposed else get_hinge_pieces()

    part = deepcopy(source)
    part.update({
        "taxonomy_1": "oobb",
        "taxonomy_2": "part",
        "taxonomy_3": "hinge",
        "taxonomy_4": item_specific,
        "taxonomy_5": f"{width}_width",
        "taxonomy_6": f"{height}_height",
        "taxonomy_7": f"{depth}_depth",
        "oobb_type": "hinge",
        "oobb_name": item_specific,
        "width": width,
        "height": height,
        "depth": depth,
        "plate_3dpr_contents": {piece["role"]: 1 for piece in pieces},
        "hinge_pieces": pieces,
        "assembly_book": define_assembly_book(source=source),
    })
    if build_oomp_id(dict(part)) != build_oomp_id(dict(source)):
        raise ValueError("Hinge size and definition taxonomy disagree. Check plate width, height and depth.")
    return part


def get_active_parts(**kwargs):
    root = kwargs.get("root", Path.cwd())
    selected = kwargs.get("filter", "")
    parts = []
    for source in load_definitions(root):
        if "hinge" in source:
            part = get_part(source=source)
        else:
            part = source
        if not selected or selected in build_oomp_id(dict(part)):
            parts.append(part)
    return parts


def main(**kwargs):
    parts = get_active_parts(**kwargs)
    import working_oomp_populate_extra_detail
    working_oomp_populate_extra_detail.main(extras=parts)

    for part in parts:
        try:
            details = part.get("oobb_details", {})
            if not isinstance(details, dict):
                raise ValueError("oobb_details must be a mapping")
            if "oobb_type" in part or "oobb_type" in details:
                # Pass every project field through, including measurements added after intake.
                fields = {key: value for key, value in part.items() if key != "oobb_details"}
                details = {"run_scad": True, "run_solidcraft": False, **fields, **details}
                part["oobb_details"] = details
            working_cad.validate(details)
        except ValueError as exc:
            raise ValueError(f"{build_oomp_id(dict(part))}: {exc}") from exc

    write_extras(parts)


if __name__ == "__main__":
    main(filter="oobb_part_hinge_")
