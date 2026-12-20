#!/usr/bin/env python3
"""Render Level5 source PDFs to PNG and build readable parts mapping legends."""
from __future__ import annotations
import csv, json, re
from pathlib import Path
import fitz
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "docs" / "schematics" / "Level5"
DPI = 180
MAX_LEGEND_WIDTH = 1800

def font(size: int, bold: bool = False):
    candidates = ["C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf"]
    for path in candidates:
        if Path(path).is_file(): return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def render(pdf: Path, out_dir: Path) -> tuple[int, list[Path]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf)
    files=[]
    for i, page in enumerate(doc, 1):
        target = out_dir / f"page-{i:03}.png"
        pix = page.get_pixmap(matrix=fitz.Matrix(DPI/72, DPI/72), alpha=False, colorspace=fitz.csRGB)
        pix.save(target)
        files.append(target)
    doc.close()
    return len(files), files

def legend(path: Path, title: str, records: list[dict[str,str]]) -> None:
    pad, row_h = 36, 52
    font_title, font_head, font_body = font(32, True), font(20, True), font(19)
    widths = [120, 180, 1000, 180]
    headers = ["SCHEMATIC #", "PART #", "DESCRIPTION / NAME", "PRICE"]
    width = min(MAX_LEGEND_WIDTH, sum(widths) + pad*2)
    height = pad*2 + 60 + row_h*(len(records)+1)
    im = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,width,10), fill="#1775B8")
    d.text((pad,24), title, font=font_title, fill="#17212B")
    d.text((pad,66), "PARTS MAPPING LEGEND  |  number on diagram → part number", font=font_body, fill="#536273")
    x=pad; y=110
    for j,h in enumerate(headers):
        d.rectangle((x,y,x+widths[j],y+row_h), fill="#EAF1F6")
        d.text((x+10,y+15),h,font=font_head,fill="#17212B")
        x += widths[j]
    y += row_h
    for i,r in enumerate(records):
        fill="#FFFFFF" if i%2 else "#F7F9FB"
        d.rectangle((pad,y,width-pad,y+row_h),fill=fill)
        vals=[r.get("schematic_number",""),r.get("part_number",""),r.get("description", ""),r.get("price","")]
        x=pad
        for j,val in enumerate(vals):
            max_chars=[14,20,88,16][j]
            val=val if len(val)<=max_chars else val[:max_chars-1]+"…"
            d.text((x+10,y+15),val,font=font_body,fill="#17212B")
            x += widths[j]
        d.line((pad,y+row_h,width-pad,y+row_h),fill="#D9E1E8",width=1)
        y += row_h
    path.parent.mkdir(parents=True,exist_ok=True)
    im.save(path, optimize=True)

def main() -> None:
    results=[]
    for readme in sorted((LIB/"Library").glob("*/*/README.md")):
        tool=readme.parent
        pdf=tool/"Schematic.pdf"
        if not pdf.is_file():
            results.append({"tool":tool.name,"status":"missing_pdf"}); continue
        with (tool/"Parts.csv").open(encoding="utf-8-sig",newline="") as f: parts=list(csv.DictReader(f))
        records=[{"schematic_number":r.get("Schematic #",""),"part_number":r.get("Part #",""),"description":r.get("Description / Name",""),"price":r.get("Price","")} for r in parts]
        image_dir=tool/"Diagram"
        page_count, images=render(pdf,image_dir)
        legend(tool/"Parts-Mapping-Legend.png",tool.name.replace("_"," "),records)
        readme_text=readme.read_text(encoding="utf-8")
        insertion="\n## Diagram and parts mapping assets\n\n"
        insertion += "- **Schematic pages:** " + ", ".join(f"[Page {i}](Diagram/{p.name})" for i,p in enumerate(images,1)) + "\n"
        insertion += "- **Parts mapping legend:** [Parts-Mapping-Legend.png](Parts-Mapping-Legend.png)\n"
        if "## Diagram and parts mapping assets" not in readme_text:
            readme.write_text(readme_text.rstrip()+"\n"+insertion,encoding="utf-8")
        results.append({"tool":tool.name,"status":"rendered","pages":page_count,"parts":len(parts),"diagram_assets":[str(p.relative_to(LIB)).replace("\\","/") for p in images]})
        print(f"{tool.parent.name}/{tool.name}: {page_count} page(s), {len(parts)} legend rows")
    summary={"dpi":DPI,"rendered_tools":sum(x["status"]=="rendered" for x in results),"total_pages":sum(x.get("pages",0) for x in results),"missing_pdf_tools":[x["tool"] for x in results if x["status"]!="rendered"],"tools":results}
    (LIB/"render-summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k!="tools"},indent=2))

if __name__=="__main__": main()
