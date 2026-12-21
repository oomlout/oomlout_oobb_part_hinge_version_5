"""Build the offline hinge lab and its individual SVG outputs from populated parts."""
from base64 import b64encode
import csv
import json
from pathlib import Path
import subprocess

import yaml

from helper.material.printed_pla.working import action as swatch
from helper.material.steel.working import action as steel


def palette(root):
    materials = yaml.safe_load((root/"helper/material/palette.yaml").read_bytes())
    colors = {}
    colors["steel"] = "#%02x%02x%02x" % tuple(steel()["rgb"])
    for key in ("teal", "black", "yellow"):
        colors[key] = "#%02x%02x%02x" % tuple(swatch(**materials[key])["rgb"])
    return colors


def write_centres(cfg, destination):
    """Report the source coordinates per link before applying assembly transforms."""
    ids = {labels: {"frame": "1", "door": "2"}.get(key, key)
           for key, labels in cfg["topology"].items()}
    with destination.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("mesh", "link", "pivot", "source_x_mm", "source_z_mm", "from_previous_mm"))
        for labels, points in cfg["centres_xz"].items():
            for i, (letter, point) in enumerate(zip(labels, points, strict=True)):
                span = cfg["reference_core"][labels[i-1:i+1]] if i else ""
                writer.writerow((ids[labels], labels, letter, *point, span))


def get_design(data, **kwargs):
    root = Path(kwargs.get("root", Path(__file__).resolve().parent))
    node = kwargs.get("node", "node")
    folder = root/"hinge"
    details = data["oobb_details"]
    cfg = dict(details["hinge"], colors=palette(root))
    cfg.pop("assembly_book", None)  # Keep the offline motion lab independent of the print guide.
    cfg["defaults"] = dict(cfg["defaults"], columns=details["width"], rows=details["height"], plate=details["depth"])
    cfg["fabrication"] = dict(cfg["fabrication"], pieces={x["role"]: x for x in details["hinge_pieces"]})
    inputs = json.dumps(cfg, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    library = "\n".join((folder/name).read_text(encoding="utf-8") for name in ("kinematics.js", "drawing.js"))
    page = (folder/"lab.html.in").read_text(encoding="utf-8")
    page = page.replace("__INPUT__", inputs).replace("__LIBRARY__", library)
    page = page.replace("__APP__", (folder/"app.js").read_text(encoding="utf-8"))
    outputs = {
        "clearswing.svg": "animation(cfg,reference,sweep(reference))",
        "oobb.svg": "animation(cfg,starter,sweep(starter))",
        "plates.svg": "plates(starter,true)",
        "pivots.svg": "pivotSections(starter)",
    }
    js = "const cfg=" + inputs + ";\n" + library + """
    const defaults={...cfg.grid,...cfg.defaults,...cfg.fabrication.dimensions};
    const starter={...defaults,...cfg.presets.compact.values};
    const reference={...defaults,...cfg.reference_core,...cfg.reference_mount,sourceProfile:true};
    """
    js += "console.log(JSON.stringify([{...fabrication(cfg,starter,sweep(starter)),reference:sweep(reference).samples}," + ",".join(outputs.values()) + "]));"
    svg = subprocess.run([node, "-"], input=js, text=True, capture_output=True, encoding="utf-8")
    if svg.returncode:
        raise RuntimeError(svg.stderr)
    model, *values = json.loads(svg.stdout)
    return cfg, model, dict(zip(outputs, values, strict=True)), page


def main(**kwargs):
    root = Path(kwargs.get("root", Path(__file__).resolve().parent))
    selected = kwargs.get("filter", "")
    folder = root/"hinge"
    for record in (root/"parts").glob("*/working.yaml"):
        data = yaml.safe_load(record.read_bytes())
        if selected not in record.parent.name or not data or "hinge" not in data:
            continue
        if data["oobb_details"]["hinge"].get("mechanism") == "opposed_four_bar":
            from hinge.fold import publish
            publish(data, record.parent, render=kwargs.get("render", True))
            continue
        cfg, model, drawings, page = get_design(data, **kwargs)
        from hinge.cad import build
        build(cfg, model, record.parent, render=kwargs.get("render", True))
        for name, body in drawings.items():
            (record.parent/name).write_text(body+"\n", encoding="utf-8")
        write_centres(cfg, record.parent/"measured_centres.csv")
        page = page.replace("__PREVIEW__", b64encode(drawings["oobb.svg"].encode()).decode("ascii"))
        page = page.replace("__ASSEMBLY__", b64encode((record.parent/"assembly.png").read_bytes()).decode("ascii"))
        # Keep both existing entry points identical to the portable single-file release.
        for destination in (root/"hinge_lab.html", folder/"lab.html", record.parent/"hinge.html"):
            destination.write_text(page, encoding="utf-8")
        print(f"Built {record.parent.name} hinge lab")


if __name__ == "__main__":
    main()
