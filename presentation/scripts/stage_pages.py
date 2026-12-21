"""Stage the public hinge examples and assembly guides for GitHub Pages."""
from html import escape
from pathlib import Path
from shutil import copyfile

import yaml

ROOT = Path(__file__).resolve().parents[2]
PAGES = "https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/"


def slug(hinge):
    lab = hinge["catalogue"]["lab"]
    return "six-bar" if lab == "hinge_lab.html" else lab.removesuffix("_lab.html").replace("_", "-")


def page(title, content):
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · OOBB hinges</title>
<style>
body{{font:1rem/1.5 system-ui,sans-serif;color:#183737;margin:0 auto;max-width:58rem;padding:1rem}}
h1{{font-size:1.6rem;margin:0}}h2{{font-size:1.15rem;margin:1.5rem 0 .4rem}}
header,nav{{display:flex;align-items:center;gap:.6rem 1rem;flex-wrap:wrap}}
header{{justify-content:space-between;border-bottom:1px solid #cbdcdb;padding-bottom:.75rem}}
a{{color:#006962;text-underline-offset:.2em}}
img{{display:block;width:100%;height:calc(100dvh - 9rem);object-fit:contain;margin:.5rem auto}}
</style>
<body>{content}</body></html>
"""


def stage(site, root=ROOT):
    site = Path(site)
    site.mkdir(parents=True, exist_ok=True)

    def publish(source, target=None):
        path = root/source
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"Invalid Pages source {source}")
        dest = site/(target or source)
        dest.parent.mkdir(parents=True, exist_ok=True)
        copyfile(path, dest)

    def motion(name, title, source, lab):
        publish(source)
        dest = site/"motion"/name
        dest.mkdir(parents=True, exist_ok=True)
        content = f"""<header><h1>{title}</h1>
<nav><a href="../../labs/{lab}/">Open lab</a><a href="../../">All hinges</a></nav></header>
<img src="../../{source}" alt="{title} opening and closing through 90 degrees">"""
        (dest/"index.html").write_text(page(title, content), "utf8")

    index = ["<header><h1>OOBB concealed hinges</h1></header>"]
    names = set()
    for path in sorted((root/"config/part_details").glob("oobb_part_hinge_*/working.yaml"), reverse=True):
        hinge = yaml.safe_load(path.read_bytes())["hinge"]
        name = slug(hinge)
        if not name or name in names or not name.replace("-", "").isalnum():
            raise ValueError(f"Invalid or duplicate lab route {name}")
        names.add(name)
        title = escape(hinge["catalogue"]["label"])
        folder = f"parts/{path.parent.name}"
        publish(hinge["catalogue"]["lab"], f"labs/{name}/index.html")
        motion(name, title, f"{folder}/oobb.svg", name)
        guide = f"{folder}/assembly/assembly_instructions.html"
        publish(guide)
        index.append(f'<h2>{title}</h2><nav><a href="labs/{name}/">Open lab</a>'
                     f'<a href="motion/{name}/">Watch motion</a><a href="{guide}">Assembly guide</a>')
        if (root/folder/"clearswing.svg").exists():
            motion("clearswing", "ClearSwing 90", f"{folder}/clearswing.svg", name)
            index.append('<a href="motion/clearswing/">ClearSwing reference</a>')
        if hinge.get("concept"):
            publish(hinge["concept"])
        index.append("</nav>")
    if not names:
        raise ValueError("No hinges found")
    for guide in (root/"output").glob("*/assembly/assembly_instructions.html"):
        publish(guide.relative_to(root))
    (site/"index.html").write_text(page("Hinge labs", "".join(index)), "utf8")


if __name__ == "__main__":
    stage(ROOT/"_assembly_site")
