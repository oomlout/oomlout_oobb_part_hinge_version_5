"""Compose and check the landscape OOBB books from the audited assembly sequence."""
from hashlib import sha256
from pathlib import Path
import csv
import json
import re
from xml.etree import ElementTree as ET

import fitz
import yaml
from PIL import Image
from reportlab.graphics import renderPDF
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas
from svglib.svglib import svg2rlg

from . import assembly_viewer
from .assembly_book_pages import page_plan
from .assembly_book_sheets import draw_parts_page, draw_workshop_page, sheet_fonts, sheet_header


def symbol(output):
    src = Path(__file__).resolve().parents[1]/"presentation/assets/oomlout-LOGO-unshaded-vector.svg"
    path, = ET.parse(src).iter("{http://www.w3.org/2000/svg}path")
    segments = re.findall(r"[Mm][^Mm]*", path.attrib["d"])
    assert segments[0].startswith("M12.5 2.49845") and len(segments) == 37
    dest = output/"assets/oomlout_logo_black.svg"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="70mm" height="40mm" '
                    'viewBox="0 0 17.5 10"><path fill="#000000" fill-rule="evenodd" d="'+
                    "".join(segments[:3])+'"/></svg>', "utf8")
    return svg2rlg(str(dest)), sha256(src.read_bytes()).hexdigest()


def image(path):
    with Image.open(path) as src:
        rgba = src.convert("RGBA")
        bounds = rgba.getchannel("A").getbbox()
        if not bounds:
            raise ValueError(f"Blank diagram {path}")
        return rgba.crop(bounds)


def fit(pdf, img, x, y, w, h, qty=1):
    _, regular, _, _ = sheet_fonts()
    count = f"x{qty}" if qty > 1 else ""
    gap = mm+pdfmetrics.stringWidth(count, regular, 5.8) if count else 0
    factor = min((w-gap)/img.width, h/img.height)
    iw, ih = img.width*factor, img.height*factor
    x, y = x+(w-iw-gap)/2, y+(h-ih)/2
    pdf.drawImage(ImageReader(img), x, y, iw, ih, mask="auto")
    if count:
        pdf.setFont(regular, 5.8)
        pdf.drawString(x+iw+mm, y, count)


def logo(pdf, drawing, x, y, width):
    pdf.saveState()
    pdf.translate(x*mm, y*mm)
    scale = width*mm/drawing.width
    pdf.scale(scale, scale)
    renderPDF.draw(drawing, pdf, 0, 0)
    pdf.restoreState()


def box(pdf, x, y, w, h, weight=3):
    pdf.setStrokeGray(0)
    pdf.setFillGray(0)
    pdf.setLineWidth(weight)
    pdf.roundRect(x*mm, y*mm, w*mm, h*mm, (3 if weight == 3 else 1.5)*mm)


def linked(pdf, label, url, x, y, font, size, max_width):
    width = pdfmetrics.stringWidth(label, font, size)
    assert width <= max_width*mm
    pdf.setFont(font, size)
    pdf.drawString(x*mm, y*mm, label)
    pdf.linkURL(url, (x*mm, y*mm-1, x*mm+width, y*mm+size), thickness=0)


def sheet_front(pdf, data, mark, complete):
    bold, regular, mono, _ = sheet_fonts()
    book = data["book"]
    box(pdf, 6, 6, 285, 198)
    logo(pdf, mark, 14, 180, 31)
    pdf.setFont(bold, 29)
    pdf.drawString(51*mm, 190*mm, book["cover_title"])
    pdf.setFont(mono, 11)
    pdf.drawString(51*mm, 181*mm, book["subtitle"])
    pdf.setLineWidth(1.1)
    pdf.line(14*mm, 175*mm, 283*mm, 175*mm)
    fit(pdf, complete, 16*mm, 30*mm, 265*mm, 140*mm)
    url = book["project_url"]
    linked(pdf, url.split("/")[-1], url, 15, 20, bold, 11, 264)
    linked(pdf, url, url, 15, 14, mono, 9, 264)


def details(pdf, data):
    bold, regular, mono, _ = sheet_fonts()
    book = data["book"]
    left, right, top, bottom = sheet_header(pdf, data, "Before you build")
    credit = data["credit"]
    y = top-7*mm
    notes = book["notes"] + [
        "Use four flush mounting screws per plate. The M3 x 12 example gives 9 mm penetration. Match the thread and length to your panels.",
        "Dry-fit the parts with a 2 mm hex key before mounting. Support the door throughout assembly.",
        "Read each sheet from left to right, starting at the top. The small boxes show only the items added at that step."]
    for i, note in enumerate(notes):
        pdf.setFont(bold, 11)
        pdf.drawString(left, y, "•")
        pdf.setFont(regular, 12)
        for line in simpleSplit(note, regular, 12, right-left-8*mm):
            pdf.drawString(left+6*mm, y, line)
            y -= 5.8*mm
        y -= 3.9*mm
    assert y > 55*mm
    pdf.setLineWidth(1.1)
    pdf.line(left, 53*mm, right, 53*mm)
    linked(pdf, f"ClearSwing 90 by {credit['creator']} on Printables", credit["page"], 14, 45, bold, 12, 260)
    pdf.setFont(regular, 10)
    for n, line in enumerate(simpleSplit(credit["relation"], regular, 10, right-left)):
        pdf.drawString(left, (38-n*5)*mm, line)
    pdf.setFont(mono, 9)
    pdf.drawString(left, 21*mm, "Rebuild with python action_make_all.py")
    pdf.setFont(regular, 10)
    pdf.drawString(left, 14*mm, "AI-generated CAD images and instructions. Errors possible. Prototype only. Physical fit and load capacity remain untested.")


def panel(pdf, data, raw, step, x, y):
    bold, _, mono, _ = sheet_fonts()
    box(pdf, x, y, 140.5, 97)
    pdf.setFont(mono, 27)
    pdf.drawString((x+4)*mm, (y+85)*mm, str(step["number"]))
    items = step["inventory"]
    width = 34
    tx = x+140.5-4-width
    ty = y+93
    h = len(items)*19+2
    box(pdf, tx, ty-h, width, h, 1.1)
    for i, (key, count) in enumerate(items.items()):
        label = data["parts"][key]["name"]
        offset = ty-2-i*19
        fit(pdf, image(raw/f"part_{key}.png"), (tx+2)*mm, (offset-8.5)*mm, 30*mm, 8.5*mm, count)
        lines = simpleSplit(label, bold, 7, 31*mm)
        assert len(lines) <= 2
        pdf.setFont(bold, 7)
        for j, line in enumerate(lines):
            pdf.drawCentredString((tx+17)*mm, (offset-12-j*3)*mm, line)
        pdf.setFont(sheet_fonts()[3], 6.4)
        pdf.drawCentredString((tx+17)*mm, (offset-12-len(lines)*3)*mm, data["parts"][key]["md5_6_alpha"])
    diagram = image(raw/f"step_{step['number']:02d}.png")
    fit(pdf, diagram, (x+4)*mm, (y+4)*mm, 96*mm, 79*mm)


def compose(output, data):
    raw = output/"render/raw"
    complete = image(raw/"complete.png")
    mark, data["logo_sha256"] = symbol(output)
    pdf = canvas.Canvas(str(output/"assembly_instructions.pdf"), pagesize=(297*mm, 210*mm),
                        invariant=True, pageCompression=1)
    pdf.setTitle(data["configuration_title"]+" | OOBB assembly instructions")
    pdf.setAuthor("Oomlout")
    for page in data["book_pages"]:
        kind = page["kind"]
        if kind == "cover":
            sheet_front(pdf, data, mark, complete)
        elif kind == "details":
            details(pdf, data)
        elif kind == "parts":
            draw_parts_page(pdf, data=data, raw=raw)
        elif kind == "instructions":
            start = page["group"]*4
            for i, step in enumerate(data["steps"][start:start+4]):
                panel(pdf, data, raw, step, 6+(i%2)*144.5, 107-(i//2)*101)
        elif kind == "summary":
            box(pdf, 6, 6, 285, 198)
            pdf.setFont(sheet_fonts()[2], 27)
            pdf.drawString(10*mm, 192*mm, str(page["number"]))
            fit(pdf, complete, 20*mm, 14*mm, 257*mm, 180*mm)
        elif kind == "spacer":
            draw_workshop_page(pdf, data=data, page=page)
        elif kind == "back":
            box(pdf, 6, 6, 285, 198)
            logo(pdf, mark, 112.5, 84.43, 72)
        pdf.showPage()
    pdf.save()

def export(output, data):
    pages = output/"pages"
    cards = output/"cards"
    for folder in (pages, cards):
        folder.mkdir(exist_ok=True)
    pdf = output/"assembly_instructions.pdf"
    sheet = Image.new("RGB", (1360, 4*488), "#dddddd")
    report = dict(pdf_sha256=sha256(pdf.read_bytes()).hexdigest(), items=data["physical_item_count"],
                  paper_mm=[297,210], parts_summary_page=data["parts_summary_page"], pages=[])
    with fitz.open(pdf) as doc:
        assert len(doc) == len(data["book_pages"]) and len(doc)%4 == 0
        for i, (page, spec) in enumerate(zip(doc, data["book_pages"], strict=True)):
            assert abs(page.rect.width/mm-297)<.02 and abs(page.rect.height/mm-210)<.02
            spans = [s for b in page.get_text("dict", flags=0)["blocks"] for line in b.get("lines",[]) for s in line["spans"]]
            assert all(s["color"] == 0 and page.rect.contains(fitz.Rect(s["bbox"])) for s in spans)
            name = f"page_{i+1:02d}.png"
            page.get_pixmap(dpi=150).save(pages/name)
            with Image.open(pages/name) as img:
                img.thumbnail((668,476), Image.Resampling.LANCZOS)
                sheet.paste(img, (6+680*(i%2),6+488*(i//2)))
            report["pages"].append(dict(spec, file=name, links=[l["uri"] for l in page.get_links()]))
            if spec["kind"] == "instructions":
                start = spec["group"]*4
                expected = []
                for j, step in enumerate(data["steps"][start:start+4]):
                    x, y = 6+(j%2)*144.5, 6+(j//2)*101
                    rect = fitz.Rect((x-1)*mm, (y-1)*mm, (x+141.5)*mm, (y+98)*mm)
                    page.get_pixmap(clip=rect, dpi=180).save(cards/f"step_{step['number']:02d}.png")
                    expected.append(str(step["number"]))
                    for key, qty in step["inventory"].items():
                        if qty>1:
                            expected.append("x"+str(qty))
                        expected.extend([data["parts"][key]["name"], data["parts"][key]["md5_6_alpha"]])
                assert "".join(page.get_text().split()) == "".join("".join(expected).split()), page.get_text()
            if spec["kind"] == "parts":
                for part in data["parts"].values():
                    assert part["md5_6_alpha"] in page.get_text()
            if spec["kind"] == "summary":
                page.get_pixmap(dpi=150).save(cards/f"step_{spec['number']:02d}.png")
    sheet.save(output/"contact_sheet.png")
    (output/"validation.json").write_text(json.dumps(report, indent=2), "utf8")


def publish(output, data):
    data["credit"] = yaml.safe_load((output.parent/"working.yaml").read_bytes())["hinge"]["credit"]
    data["book_pages"] = page_plan(step_count=len(data["steps"]))
    data["parts_summary_page"] = next(i for i,p in enumerate(data["book_pages"],1) if p["kind"]=="parts")
    data["summary_inventory"] = {"printed":[], "hardware":[]}
    for part in data["parts"].values():
        group = "printed" if "index" in part else "hardware"
        data["summary_inventory"][group].append(part)
    with (output/"parts.csv").open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["key","name","quantity","index","id","md5","md5_6_alpha","bip39","source","identity_source"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(data["parts"].values())
    compose(output, data)
    (output/"assembly_manifest.json").write_text(json.dumps(data, indent=2), "utf8")
    export(output, data)
    assembly_viewer.publish(output=output, data=data)
