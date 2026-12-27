"""Refresh the two landing pages for each built part without running CAD tools."""
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import quote

import yaml
from presentation.scripts.stage_pages import PAGES, slug

ROOT = Path(__file__).resolve().parent
START = "<!-- oomp:readme:start -->"
END = "<!-- oomp:readme:end -->"
NOTICE = "AI-generated reference, made primarily for reuse with AI tools. Check the details against the physical part."
ORIGIN = ("> This is an entirely AI-generated coding project. The source code is largely unreadable by humans, "
          "but usable generated files are included. It is published so others can use their own AI tools "
          "to understand, modify and regenerate the design.")


def update(path, body):
    """Only replace our generated block. Keep hand-written text outside it."""
    prior = path.read_text(encoding="utf-8") if path.exists() else ""
    block = f"{START}\n{body.strip()}\n{END}"
    if START in prior or END in prior:
        if prior.count(START) != 1 or prior.count(END) != 1 or prior.index(END) < prior.index(START):
            raise ValueError(f"Check README markers in {path}")
        text = prior.split(START)[0] + block + prior.split(END)[1]
    else:
        text = (prior.rstrip() + "\n\n" if prior else "") + block + "\n"
    if text != prior:
        path.write_text(text, encoding="utf-8")


def links(folder, entries):
    return " · ".join(f"[{label}]({quote(name)})" for label, name in entries
                       if (folder/name).is_file() and (folder/name).stat().st_size)


def plain(value):
    return escape(" ".join(str(value).split())).replace("[", "&#91;").replace("]", "&#93;")


def inspiration(hinge):
    c = hinge["credit"]
    return (f"**Inspiration** · [{c['project']}]({c['page']}) by {c['creator']} "
            f"on Printables. The original assembly guide "
            f"credits {c['guide_author']}. {plain(c['relation'])}")


def guide_links(folder):
    base = f"parts/{folder.name}/assembly/assembly_instructions"
    raw = "https://raw.githubusercontent.com/oomlout/oomlout_oobb_part_hinge_version_5/main/"
    return (f"[Open guide]({PAGES}{base}.html)", f"[Full assembly guide (PDF)]({raw}{base}.pdf)",
            f"[Offline assembly guide (HTML)]({raw}{base}.html)")


def demo_links(hinge):
    name = slug(hinge)
    return f"[Open lab]({PAGES}labs/{name}/) · [Watch motion]({PAGES}motion/{name}/)"


def catalogue(root, designs):
    from presentation.scripts.working_image_main import SOURCE, main_image_markdown

    designs.sort(key=lambda item: item[1].get("mechanism") == "opposed_four_bar")
    primary, hinge = designs[0]
    sections = [inspiration(hinge)]
    if (primary/"clearswing.svg").exists():
        p = primary.relative_to(root).as_posix()
        sections.append(f"Compare the [ClearSwing motion]({PAGES}motion/clearswing/) with "
                        f"[the OOBB six-bar]({PAGES}motion/{slug(hinge)}/) or inspect the [measured pivots]({p}/measured_centres.csv).")
    for folder, design in designs:
        if (folder/"assembly/assembly_instructions.html").exists():
            sections.append(f"**{design['catalogue']['label']}** · " + " · ".join(guide_links(folder)))
    if (root/"output/main/working.3mf").exists():
        sections.append("[Both hinges · P1S project](output/main/working.3mf) · [Plate index](output/main/README.md)")
    photo = (root/SOURCE).is_file()
    src = SOURCE if photo else primary.relative_to(root)/"installed.jpg"
    alt = "Workshop photo" if photo else f"Blender render of the {hinge['catalogue']['label']} on an open door"
    hero = main_image_markdown(root=root, source=src, alt=alt)
    if hero:
        sections.append(hero)
    if (root/"presentation/hinges.blend").is_file():
        sections.append("[Editable Blender scenes](presentation/hinges.blend) · "
                        "The installed views are renders of the printable parts and modelled hardware.")
    sections.extend([ORIGIN, "## Choose a hinge"])
    rows = ["| Installed view | Mounting and clearance | Try it and build it |", "| --- | --- | --- |"]
    kits = []

    for folder, design in designs:
        detail = design["catalogue"]
        rel = folder.relative_to(root).as_posix()+"/"
        label = plain(detail["label"])
        thumb = "installed.jpg" if (folder/"installed.jpg").exists() else "assembly.png"
        image = f'[<img src="{rel}{thumb}" width="200" alt="{label}">]({rel})' if (folder/thumb).exists() else ""
        files = demo_links(design)
        if (folder/"animation.scad").is_file():
            files += f" · [OpenSCAD]({rel}animation.scad)"
        if (folder/"assembly/assembly_instructions.html").is_file():
            online, pdf, offline = guide_links(folder)
            files += f" · {online} · {pdf}"

        rows.append(f"| {image} | **[{label}]({rel})** · {plain(detail['fit'])} | {files} |")
        downloads = links(root, [("P1S", rel+"p1s/working.3mf"), ("Geometry only", rel+"working.3mf"), ("STL", rel+"3dpr.stl"),
                                 ("Bed layout", rel+"plates.yaml")])
        kits.append(f"- **[{label}]({rel})** · {downloads}<br>{plain(detail['printing'])}")
    sections.extend(["\n".join(rows), "## 3D Print",
                     "The P1S projects use PLA at 0.2 mm for a fit check. For the proposed PETG build, change the filament profile and slice again. Check the preview before printing. The six-bar project pauses after 4.4 mm for nine M3 nuts. **Add this pause yourself when using the geometry-only files.**",
                     "\n".join(kits)])
    return sections


def part_pages(folder, source, data):
    title = plain(data.get("title") or data.get("name_proper") or folder.name.replace("_", " ").capitalize())
    norm = folder/"oomp_normalized"
    prefix = "oomp_normalized/"
    pres = prefix+"presentation/"
    cad = prefix+"oomp/"
    hero = next((p for p in (pres+"contact_sheet.png", pres+"images/pcb_studio.png",
                              pres+"images/pcb_3d_populated.png", pres+"images/pcb_isometric.png",
                              "true.png", "3dpr.png", "working.png", "assembly.png", "oobb.svg") if (folder/p).is_file()), None)
    human = [f"# {title}", NOTICE, "[AI notes](README_AI.md) · [Project overview](../../README.md)"]
    tech = [f"# {title} · AI notes", f"Part ID `{folder.name}`",
            "[Part overview](README.md) · [Project workflow](../../README_AI.md)"]
    if source.is_file():
        tech.append(f"Edit the [source definition](../../config/part_details/{folder.name}/working.yaml). "
                    "Preserve taxonomy, evidence and unrelated fields.")
    else:
        tech.append("Check [legacy inputs](../../working_manual.yaml) before editing this part.")
    tech.append(links(folder, [("Populated record", "../../parts_source/"+folder.name+"/working.yaml"),
                               ("Generated record", "working.yaml"), ("Output hashes", prefix+"generated.json")]))
    marker = norm/"definition.sha256"
    if source.is_file() and marker.exists() and marker.read_text().strip() != sha256(source.read_bytes()).hexdigest():
        human.append("**The source changed after generation. Rebuild before using these files.**")
        tech.append("The source hash differs from the build record. Regenerate before relying on the outputs.")
    if data.get("variant") and "hinge" not in data:
        human.append(plain(data["variant"]))
    if "hinge" in data:
        hinge = data["hinge"]
        hardware = hinge["fabrication"]
        record = yaml.safe_load((folder/"working.yaml").read_bytes())
        pieces = record["hinge_pieces"]
        title = plain(hinge["catalogue"]["label"])
        human[:3] = [f"# {title}", plain(data["variant"]), inspiration(hinge)]
        tech[0] = f"# {title} · AI notes"
        tech.extend(["## Design credit", inspiration(hinge),
                     "See `hinge.credit.attribution_evidence` in the source definition for the credit check."])
        if (folder/"assembly/assembly_instructions.html").exists():
            human.append(" · ".join(guide_links(folder)))
        tech.extend(["## Printed pieces", "[Piece index](pieces.json) · [P1S plate record](p1s/plates.yaml)",
                     "Keep each index tied to its named export. Run `python working_3mf.py --slice` after "
                     "the hinge build, then rebuild the assembly guides. Verify the material, supports and "
                     "nut clearances on a test print."])
        hero = "installed.jpg" if (folder/"installed.jpg").exists() else hero
        if hero:
            human.append(f"[![Blender render of {title}]({hero})]({hero})")
        shot = hinge["installation"]
        demos = demo_links(hinge)
        if (folder/"clearswing.svg").is_file():
            demos += f" · [ClearSwing motion]({PAGES}motion/clearswing/)"
        human.extend([demos, plain(hinge["catalogue"]["fit"]), ORIGIN, "AI-generated CAD images and instructions. Errors possible.",
                      "[Project overview](../../README.md) · [Blender scenes](../../presentation/hinges.blend) · "
                      "[AI notes](README_AI.md)", "## 3D Print"])
        tech.extend(["## Installation render", f"Open **{shot['title']}** at {shot['angle']}° in the "
                     f"[Blender file](../../presentation/hinges.blend). {plain(shot['note'])}",
                     "Run `python working_lifestyle.py` after generating the meshes. "
                     "Then run `python action_generate_readmes.py`."])
        human.append(links(folder, [("P1S project", "p1s/working.3mf"), ("Piece index", "pieces.json"),
                                    ("Geometry only · 3MF", "working.3mf"),
                                    ("Print set · STL", "3dpr.stl"),
                                    ("Print layout · SCAD", "3dpr.scad"),
                                    ("Bed positions", "plates.yaml"),
                                    ("Assembly view", "assembly.png"),
                                    ("Assembled", "assembled.scad"),
                                    ("Exploded", "exploded.scad"),
                                    ("Animate", "animation.scad"),
                                    ("Interference test", "test.scad"),
                                    ("Corner access", "clearance.scad"),
                                    ("Assembly · GLB", "assembly.glb"),
                                    ("Pivot sections", "pivots.svg"),
                                    ("Plate outlines", "plates.svg"),
                                    ("Measured centres", "measured_centres.csv")]))
        opposed = hinge.get("mechanism") == "opposed_four_bar"
        human.append(f"The P1S project uses {data['print_project']['filament_preset']} for a fit check. "
                     "Change the profile and slice again for PETG. " + data["print_project"]["notes"])
        rows = ["| View | Piece | Named export and individual files |", "| --- | --- | --- |"]
        for piece in sorted(pieces, key=lambda item: item["index"]):
            role = piece["role"]
            name = role.replace("_", " ")
            image = f'<img src="{role}.png" alt="{name}" width="84">' if (folder/(role+".png")).exists() else ""
            leaf = f"part_{piece['index']}"
            rows.append(f"| {image} | [{piece['index']}. {name}]({leaf}/) | `{role}.stl` · "
                        f"[STL]({leaf}/3dpr.stl) · [SCAD]({leaf}/3dpr.scad) |")
        human.extend([plain(hardware["print_notes"]), "## Parts", "\n".join(rows),
                      "## Assembly", plain(hardware["fasteners"])])
        if (folder/"assembly/assembly_instructions.html").exists():
            guide = " · ".join(guide_links(folder))
            human.extend([guide, "Gather the parts on page 3. Use the pictures below alongside the booklet. "
                          "The small box in each picture shows what to add."])
            for number, step in enumerate(hinge["assembly_book"]["steps"], 1):
                panel = f"assembly/cards/step_{number:02d}.png"
                title = plain(step["title"])
                human.extend([f"### {number}. {title}", plain(step["action"]),
                              f'[<img src="{panel}" width="410" alt="Step {number}. {title}">]({panel})'])
            tech.extend(["## Assembly book", "[Manifest](assembly/assembly_manifest.json) · "
                         "[Quantities](assembly/parts.csv) · [Page checks](assembly/validation.json) · "
                         "[Contact sheet](assembly/contact_sheet.png) · [Editable assembly](assembly/render/raw/working.blend)",
                         "Edit `hinge.assembly_book` in the source definition. Repopulate and run "
                         "`python working_assembly.py` after the meshes and thumbnails are current. "
                         "Refresh these pages with `python action_generate_readmes.py`."])
        if opposed:
            human.extend(["## Fit", plain(hardware["fit_notes"]), plain(hinge["results"]),
                          plain(hinge["assumptions"])])
            tech.extend(["## Opposed four-bar", plain(hinge["evidence"]),
                         f"[Original motion study]({PAGES}{hinge['concept']}) · "
                         f"[Four-bar reference]({hinge['reference']})",
                         plain(hinge["coordinates"]), plain(hinge["results"]),plain(hinge["assumptions"]),
                         links(folder, [("Fit report","fit_check.json")]),
                         "Run `python action_make_all.py` and `python tests/test_fold.py` from the project root. "
                         "The SCAD test shows interference in red. The travel stops are checked by driving "
                         "the geometry one degree beyond each limit."])
        else:
            human.extend(["## Fit", plain(hardware["fit_notes"])])
            tech.extend(["## Motion study",
                         plain(hardware["joints"]),
                         plain(hinge["evidence"]), plain(hinge["design_notes"]), plain(hinge["assumptions"]),
                         "## Prototype", plain(hardware["process"]), plain(hardware["plates"]),
                         plain(hardware["fit_notes"]), links(folder, [("Fit report", "fit_check.json")]),
                         f"[Countersunk screw data]({hardware['sources']['screw']}) · "
                         f"[Hex nut data]({hardware['sources']['nut']})",
                         "Use `python action_make_all.py` for the full build. After changes to the setup, run "
                         "`python tests/test_hinge.py` at the repository root. "
                         "Run `python hinge/measure.py` to compare against the local 3MF archives."])
    if (norm/"oomp/interface.step").is_file():
        human.append("This model shows the board outline and headers only. Verify the mounting pattern and pinout on a sample before use.")
    if hero and "hinge" not in data:
        human.append(f"[![AI-generated view of {title}]({hero})]({hero})")
    for group in (
        [("Print A4", pres+"board_reference.pdf"), ("Full reference", pres+"contact_sheet.pdf"),
         ("Dimensions", pres+"images/dimensions_a4.pdf"), ("Pin map", pres+"pinout.csv"),
         ("Components", pres+"bom.csv")],
        [("Bare STEP", cad+"bare.step"), ("Header STEP", cad+"interface.step"),
         ("KiCad project", cad+"working.kicad_pro"), ("PCB", cad+"working.kicad_pcb"),
         ("Schematic", cad+"working.kicad_sch"), ("Package notes", prefix+"README.md")],
        [("STEP", "true.step"), ("STL", "3dpr.stl"), ("OpenSCAD", "3dpr.scad"), ("Drawing", "working.svg")],
    ):
        if "hinge" not in data:
            human.append(links(folder, group))
    if norm.is_dir():
        tech.extend(["## Source and build",
                     links(folder, [("Manifest", prefix+"original/source_manifest.yaml"),
                                    ("Original PCB", prefix+"original/working.kicad_pcb"),
                                    ("Converted PCB", prefix+"original_converted/working.kicad_pcb"),
                                    ("OOMP project", cad+"working.kicad_pro"),
                                    ("Matches", cad+"matches.json"), ("Footprint table", cad+"fp-lib-table"),
                                    ("Library licence", cad+"libraries/LICENSE.md")])])
        manifest = norm/"original/source_manifest.yaml"
        if manifest.is_file():
            record = yaml.safe_load(manifest.read_bytes()) or {}
            if record.get("origin"):
                tech.append("Source origin — "+plain(record["origin"])+". "+plain(record.get("scope","")))
        if (folder.parents[1]/"action_generate_breakout.py").is_file():
            tech.append(f"Rebuild from the repository root with `py -3.12 action_generate_breakout.py {folder.name}`.")
        tech.append("## Evidence and checks")
        for key in ("identity_evidence","geometry_evidence","coordinate_system"):
            if data.get(key):
                tech.append(plain(data[key]))
        for group, keys in (("interface", ("numbering","orientation","row_order")),
                            ("electronics", ("placement_assumption","matching_notes","unknowns"))):
            details = data.get(group) or {}
            tech.append(" ".join(plain(details[k]) for k in keys if details.get(k)))
        tech.append(links(folder, [("Pin numbers and local pads", pres+"pinout.csv"),
                                   ("Component evidence", pres+"bom.csv"),
                                   ("Board checks", cad+"working.kicad.drc"),
                                   ("Electrical checks", cad+"working.kicad.erc")]))
        pending = [key for key in ("board_revision","measurements","component_review","connections",
                                    "continuity_review","pinout_review","schematic_review","verification")
                   if key in data and not data[key]]
        if pending:
            tech.append("Still open in the source record — " + ", ".join(f"`{k}`" for k in pending) + ".")
    else:
        tech.append("Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.")
    for name, sections in [("README.md", human), ("README_AI.md", tech)]:
        update(folder/name, "\n\n".join(s for s in sections if s))
    return title, hero


def generate(root=ROOT, only=None):
    entries = []
    designs = []
    for path in sorted((root/"parts").glob("*/working.yaml")):
        folder = path.parent
        source = root/"config/part_details"/folder.name/"working.yaml"
        if not source.is_file() and not (folder/"oomp_normalized").is_dir():
            continue
        data = yaml.safe_load((source if source.is_file() else path).read_bytes())
        if only is None or folder.name == only:
            title, hero = part_pages(folder, source, data)
        else:
            title = plain(data.get("title") or folder.name.replace("_"," "))
            hero = "oomp_normalized/presentation/contact_sheet.png"
        if (folder/"README.md").is_file():
            if "hinge" in data:
                designs.append((folder, data["hinge"]))
            else:
                entries.append((folder, title, hero))
    landing = root/"README.md"
    if landing.is_file() and START in landing.read_text(encoding="utf-8"):
        overview = catalogue(root, designs) if designs else []
        for folder, title, hero in entries:
            rel = "parts/"+quote(folder.name)+"/"
            line = f"[{title}]({rel}README.md)"
            if (folder/"hinge.html").is_file():
                line += f" · [Offline configurator]({rel}hinge.html)"
            if (folder/"oomp_normalized/presentation/board_reference.pdf").is_file():
                line += f" · [Print A4]({rel}oomp_normalized/presentation/board_reference.pdf)"
            overview.append(line)
            if len(entries)==1 and hero and (folder/hero).is_file():
                overview.append(f"[![AI-generated view of {title}]({rel}{hero})]({rel}README.md)")
        update(landing, "\n\n".join(overview) or "No parts have been generated yet.")


if __name__ == "__main__":
    generate()
    import working_showcase
    working_showcase.main()
