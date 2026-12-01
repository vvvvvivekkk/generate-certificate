#!/usr/bin/env python3
"""
IgniteXT Certificate Maker — personal edition.

Edit the lists below, then run:   python make_certificates.py
PDFs will appear in the output/ folder (one per student).

One-time install:
    pip install weasyprint pillow
    # macOS:          brew install poppler pango
    # Ubuntu/Debian:  sudo apt install poppler-utils libpango-1.0-0 libpangoft2-1.0-0
"""

# ═══════════════════════════════════════════════════════════════════════
# 🎓  EDIT THIS SECTION — everything below the "END" line is machinery
# ═══════════════════════════════════════════════════════════════════════

# ─── Cohort-wide settings (same on every certificate in this run) ────
COHORT_LABEL   = "Cohort N°01 · 2026"         # small label at top-right
COURSE_NAME    = "AI Engineering Cohort"       # the course / bootcamp name
EMPHASIS_WORD  = "Engineering"                  # the one word in orange italic
DURATION       = "2 — Month Live Program"       # line between cobalt bars
ORGANIZATION   = "IgniteXT Student Community"
CERT_TITLE     = "Certificate of Completion"

# ─── Signatures ──────────────────────────────────────────────────────
SIG1_NAME = "Sadgun Raj"
SIG1_ROLE = "Program Coordinator"
SIG2_NAME = "Aleti Vivek Reddy"
SIG2_ROLE = "Co-Founder, IgniteXT"

# ─── Students ────────────────────────────────────────────────────────
# Add / remove names here. One entry per student:
#     ("Student Name",  "CERT-ID",  "DD/MM/YYYY")
#
# For a BLURRED sample / preview certificate, add True at the end:
#     ("Chandana Reddy", "IGX-AEC-2026-00", "22/10/2026", True)
#
STUDENTS = [
    ("Chandana Reddy",  "IGX-AEC-2026-00", "22/10/2026", True),   # ← sample preview
    ("Priya Sharma",    "IGX-AEC-2026-01", "15/01/2027"),
    ("Rohan Kapoor",    "IGX-AEC-2026-02", "15/01/2027"),
    ("Aditi Patel",     "IGX-AEC-2026-03", "15/01/2027"),
    # add more rows here, one per line...
]

# ═══════════════════════════════════════════════════════════════════════
#                   END of the editable section.
# ═══════════════════════════════════════════════════════════════════════

import os
import re
import sys
import subprocess
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

HERE   = Path(__file__).parent.resolve()
ASSETS = HERE / "assets"
OUTPUT = HERE / "output"
LOGO   = ASSETS / "ignitext_logo.png"
SIG1   = ASSETS / "sig_sadgun.png"
SIG2   = ASSETS / "sig_vivek.png"


def check_dependencies():
    """Fail fast with a clear message if anything is missing."""
    missing = []
    try:
        import weasyprint  # noqa: F401
    except Exception:
        missing.append("weasyprint")
    try:
        from PIL import Image  # noqa: F401
    except Exception:
        missing.append("pillow")
    if missing:
        print("❌  Missing Python packages: " + ", ".join(missing))
        print("    Install with:  pip install " + " ".join(missing))
        sys.exit(1)
    if subprocess.run(["which", "pdftoppm"], capture_output=True).returncode != 0:
        print("⚠️   `pdftoppm` not found — PDFs will be written but PNG previews will be skipped.")
        print("    Install with:  brew install poppler  (macOS)")
        print("                  sudo apt install poppler-utils  (Ubuntu/Debian)")
        print()
    for p in (ASSETS, LOGO, SIG1, SIG2):
        if not p.exists():
            print(f"❌  Missing asset:  {p}")
            print("    Make sure you kept the assets/ folder next to this script.")
            sys.exit(1)


# ═══ Name rendering (as an image so we can blur when requested) ═══
def render_name_png(text: str, blurred: bool, out_path: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter

    font_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/Library/Fonts/Times New Roman Bold.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
        "C:/Windows/Fonts/timesbd.ttf",
    ]
    font_path = next((p for p in font_candidates if os.path.exists(p)), None)
    if font_path is None:
        raise RuntimeError("No serif font found; install one or edit font_candidates above.")

    tmp = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    font = ImageFont.truetype(font_path, 130)
    bbox = td.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = 40
    W, H = tw + pad * 2, th + pad * 2

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((pad - bbox[0], pad - bbox[1]), text, fill=(17, 17, 17, 255), font=font)
    if blurred:
        img = img.filter(ImageFilter.GaussianBlur(radius=12))
    img.save(out_path, "PNG")


# ═══ Course-name HTML (wraps the emphasis word in orange italic) ═══
def build_course_html(course: str, emphasis: str) -> str:
    if not emphasis or emphasis not in course:
        return course
    before, _, after = course.partition(emphasis)
    return f'{before}<span class="emph">{emphasis}</span>{after}'


# ═══ The certificate HTML template ═══
# Uses @@PLACEHOLDER@@ markers (not {PLACEHOLDER}) so CSS curly braces don't clash.
TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>@@CERT_TITLE@@ — @@STUDENT_NAME@@</title>
<style>
@import url("https://fonts.googleapis.com/css2?family=Fraunces:ital,wght@0,400;0,700;0,900;1,900&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;700&display=swap");
@page { size: A4 landscape; margin: 0; }
*{box-sizing:border-box;margin:0;padding:0}
:root{--cream:#F5EFE4;--ink:#111111;--cobalt:#2B4EFF;--orange:#E85D2F;--charcoal:#4A4A48}
body{font-family:"Inter","Helvetica",sans-serif;color:var(--ink);background:var(--cream)}
.page{width:297mm;height:210mm;position:relative;overflow:hidden;background:var(--cream);padding:12mm 18mm 10mm 18mm}
.dots{position:absolute;inset:0;background-image:radial-gradient(circle,rgba(43,78,255,.08) 1px,transparent 1.3px);background-size:6mm 6mm;z-index:0}
.bg-ai{position:absolute;right:-6mm;bottom:-12mm;font-family:"Fraunces",serif;font-weight:900;font-size:180pt;line-height:.85;color:var(--cobalt);opacity:.07;letter-spacing:-.05em;z-index:0}
.bg-ai-tl{position:absolute;left:-8mm;top:30mm;font-family:"Fraunces",serif;font-weight:900;font-size:110pt;line-height:.85;color:var(--orange);opacity:.06;letter-spacing:-.05em;transform:rotate(-12deg);z-index:0}
.bg-code{position:absolute;top:50mm;left:3mm;font-family:"JetBrains Mono",monospace;font-size:6pt;color:var(--cobalt);opacity:.18;line-height:1.5;transform:rotate(-90deg);transform-origin:top left;white-space:nowrap;z-index:0}
.bg-code-right{position:absolute;bottom:40mm;right:2mm;font-family:"JetBrains Mono",monospace;font-size:6pt;color:var(--orange);opacity:.16;line-height:1.5;transform:rotate(90deg);transform-origin:bottom right;white-space:nowrap;z-index:0}
.tech-word{position:absolute;font-family:"Fraunces",serif;font-weight:900;font-style:italic;color:var(--cobalt);opacity:.05;letter-spacing:-.02em;z-index:0}
.tech-rag{top:72mm;left:20mm;font-size:48pt}
.tech-llm{top:88mm;right:22mm;font-size:42pt;color:var(--orange);opacity:.06}
.tech-agent{bottom:60mm;left:32mm;font-size:38pt}
.tech-xf{bottom:85mm;right:50mm;font-size:32pt;opacity:.045}
.bracket{position:absolute;font-family:"JetBrains Mono",monospace;font-weight:700;color:var(--cobalt);opacity:.22;z-index:0}
.bracket-tl{top:8mm;left:8mm;font-size:20pt}.bracket-tr{top:8mm;right:8mm;font-size:20pt}
.bracket-bl{bottom:8mm;left:8mm;font-size:20pt}.bracket-br{bottom:8mm;right:8mm;font-size:20pt}
.node{position:absolute;width:2.5mm;height:2.5mm;border-radius:50%;background:var(--cobalt);opacity:.4;z-index:0}
.node-orange{background:var(--orange)}
.n1{top:42mm;left:55mm}.n2{top:58mm;left:48mm;opacity:.2}.n3{top:72mm;right:60mm;opacity:.25}
.n4{bottom:70mm;left:65mm;opacity:.3}.n5{bottom:95mm;right:45mm;opacity:.35}
.header{position:relative;z-index:2;display:grid;grid-template-columns:auto 1fr;gap:6mm;align-items:center;margin-bottom:14mm}
.logo{width:24mm;height:auto}
.brand-strip{text-align:right}
.brand-strip .cohort-label{font-family:"JetBrains Mono",monospace;font-size:8.5pt;letter-spacing:.3em;color:var(--cobalt);text-transform:uppercase;margin-bottom:2mm}
.brand-strip .brand-name{font-family:"Fraunces",serif;font-weight:700;font-style:italic;font-size:11pt;color:var(--charcoal)}
.content{position:relative;z-index:2;text-align:center}
.cert-title{font-family:"Fraunces",serif;font-weight:900;font-size:30pt;line-height:1;letter-spacing:-.015em;color:var(--ink);margin-bottom:11mm}
.presented-to{font-size:11pt;color:var(--charcoal);margin-bottom:7mm;letter-spacing:.02em}
.name-wrap{display:flex;justify-content:center;align-items:center;margin-bottom:1mm;height:22mm;position:relative}
.name-img{height:22mm;width:auto}
.rule{height:1pt;background:var(--cobalt);margin:7mm auto 10mm auto;width:60%}
.completing{font-size:11pt;color:var(--charcoal);margin-bottom:6mm}
.course{font-family:"Fraunces",serif;font-weight:900;font-size:24pt;line-height:1;color:var(--cobalt);letter-spacing:-.02em;margin-bottom:5mm;white-space:nowrap;display:inline-block;position:relative}
.course .emph{color:var(--orange);font-style:italic;position:relative;display:inline-block}
.course .emph::after{content:"";position:absolute;left:0;right:0;bottom:-2mm;height:2.5mm;background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 20'><path d='M3 14 Q 60 2 140 10 T 297 8' stroke='%232B4EFF' stroke-width='3' fill='none' stroke-linecap='round'/></svg>") no-repeat center/100% 100%}
.duration{font-family:"JetBrains Mono",monospace;font-size:9pt;letter-spacing:.2em;color:var(--charcoal);text-transform:uppercase;margin:12mm 0 5mm 0}
.duration-line{display:inline-block;vertical-align:middle;height:1pt;background:var(--cobalt);width:18mm;margin:0 4mm;opacity:.5}
.conducted{font-size:10pt;color:var(--charcoal);margin-top:3mm}
.conducted strong{color:var(--ink);font-weight:700;font-size:11.5pt}
.bottom{position:absolute;left:18mm;right:18mm;bottom:10mm;z-index:2;display:grid;grid-template-columns:1fr 1fr 1fr;gap:10mm;align-items:end}
.meta-left,.meta-right{text-align:left}.meta-right{text-align:right}
.meta-label{font-family:"JetBrains Mono",monospace;font-size:7.5pt;letter-spacing:.22em;color:var(--cobalt);text-transform:uppercase;margin-bottom:2.5mm}
.meta-value{font-size:10.5pt;color:var(--ink);font-weight:600}
.sig-block{text-align:center}
.sig-pair{display:grid;grid-template-columns:1fr 1fr;gap:14mm}
.sig-col img{height:15mm;max-width:100%;display:block;margin:0 auto 2mm auto}
.sig-line{height:1pt;background:var(--cobalt);width:85%;margin:0 auto 2mm auto}
.sig-name{font-size:10pt;color:var(--ink);font-weight:700}
.sig-role{font-size:8pt;color:var(--charcoal);margin-top:.5mm}
</style></head><body>
<div class="page">
  <div class="dots"></div><div class="bg-ai">AI</div><div class="bg-ai-tl">AI</div>
  <div class="bg-code">from langchain import OpenAI &nbsp;&nbsp; llm = OpenAI() &nbsp;&nbsp; docs = loader.load() &nbsp;&nbsp; chain = RetrievalQA(llm, vectorstore) &nbsp;&nbsp; print(chain.run(query))</div>
  <div class="bg-code-right">agent = create_react_agent(llm, tools) &nbsp;&nbsp; response = agent.invoke(query) &nbsp;&nbsp; from langgraph import StateGraph &nbsp;&nbsp; workflow = StateGraph(AgentState)</div>
  <div class="tech-word tech-rag">RAG</div><div class="tech-word tech-llm">LLM</div>
  <div class="tech-word tech-agent">Agent</div><div class="tech-word tech-xf">Transformer</div>
  <div class="bracket bracket-tl">{</div><div class="bracket bracket-tr">}</div>
  <div class="bracket bracket-bl">&lt;/&gt;</div><div class="bracket bracket-br">#!/</div>
  <div class="node n1"></div><div class="node node-orange n2"></div><div class="node n3"></div>
  <div class="node node-orange n4"></div><div class="node n5"></div>
  <div class="header">
    <img src="@@LOGO_URI@@" alt="igniteXT" class="logo">
    <div class="brand-strip">
      <div class="cohort-label">@@COHORT_LABEL@@</div>
      <div class="brand-name">@@ORGANIZATION@@</div>
    </div>
  </div>
  <div class="content">
    <h1 class="cert-title">@@CERT_TITLE@@</h1>
    <div class="presented-to">This certificate is proudly presented to</div>
    <div class="name-wrap"><img src="@@NAME_IMG_URI@@" alt="@@STUDENT_NAME@@" class="name-img"></div>
    <div class="rule"></div>
    <div class="completing">For successfully completing the</div>
    <div class="course">@@COURSE_HTML@@</div>
    <div class="duration"><span class="duration-line"></span>@@DURATION@@<span class="duration-line"></span></div>
    <div class="conducted">conducted by <strong>@@ORGANIZATION@@</strong></div>
  </div>
  <div class="bottom">
    <div class="meta-left">
      <div class="meta-label">Certificate ID</div>
      <div class="meta-value">@@CERT_ID@@</div>
    </div>
    <div class="sig-block"><div class="sig-pair">
      <div class="sig-col">
        <img src="@@SIG1_URI@@" alt="@@SIG1_NAME@@"><div class="sig-line"></div>
        <div class="sig-name">@@SIG1_NAME@@</div><div class="sig-role">@@SIG1_ROLE@@</div>
      </div>
      <div class="sig-col">
        <img src="@@SIG2_URI@@" alt="@@SIG2_NAME@@"><div class="sig-line"></div>
        <div class="sig-name">@@SIG2_NAME@@</div><div class="sig-role">@@SIG2_ROLE@@</div>
      </div>
    </div></div>
    <div class="meta-right">
      <div class="meta-label">Date of Completion</div>
      <div class="meta-value">@@DATE@@</div>
    </div>
  </div>
</div></body></html>"""


def file_uri(p: Path) -> str:
    return "file://" + str(p.resolve())


def make_one_certificate(name: str, cert_id: str, date: str, blurred: bool) -> Path:
    from weasyprint import HTML

    safe = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")
    base = OUTPUT / f"{safe}_{cert_id}"
    name_png = OUTPUT / f"_name_{safe}_{cert_id}.png"
    render_name_png(name, blurred, name_png)

    substitutions = {
        "LOGO_URI":      file_uri(LOGO),
        "SIG1_URI":      file_uri(SIG1),
        "SIG2_URI":      file_uri(SIG2),
        "NAME_IMG_URI":  file_uri(name_png),
        "COHORT_LABEL":  COHORT_LABEL,
        "ORGANIZATION":  ORGANIZATION,
        "CERT_TITLE":    CERT_TITLE,
        "STUDENT_NAME":  name,
        "COURSE_HTML":   build_course_html(COURSE_NAME, EMPHASIS_WORD),
        "DURATION":      DURATION,
        "CERT_ID":       cert_id,
        "DATE":          date,
        "SIG1_NAME":     SIG1_NAME,
        "SIG1_ROLE":     SIG1_ROLE,
        "SIG2_NAME":     SIG2_NAME,
        "SIG2_ROLE":     SIG2_ROLE,
    }
    html = TEMPLATE
    for key, value in substitutions.items():
        html = html.replace(f"@@{key}@@", str(value))

    pdf_path = base.with_suffix(".pdf")
    HTML(string=html, base_url=str(HERE)).write_pdf(pdf_path, presentational_hints=True)

    # Also render a PNG preview if pdftoppm is available
    if subprocess.run(["which", "pdftoppm"], capture_output=True).returncode == 0:
        subprocess.run(
            ["pdftoppm", "-r", "200", "-png", str(pdf_path), str(base.with_suffix(""))],
            capture_output=True,
        )

    # Cleanup name-image artifact
    name_png.unlink(missing_ok=True)

    return pdf_path


def main() -> None:
    check_dependencies()
    OUTPUT.mkdir(exist_ok=True)

    n = len(STUDENTS)
    if n == 0:
        print("No students in STUDENTS list. Add some entries and run again.")
        sys.exit(0)

    print(f"\n🎓  Making {n} certificate{'s' if n != 1 else ''} for: {COURSE_NAME}\n")
    for i, row in enumerate(STUDENTS, 1):
        if len(row) < 3:
            print(f"  {i:>3}. ⚠️  skipped (needs at least name, cert_id, date): {row}")
            continue
        name, cert_id, date = row[0], row[1], row[2]
        blurred = row[3] if len(row) > 3 else False
        try:
            pdf = make_one_certificate(name, cert_id, date, blurred)
        except Exception as e:
            print(f"  {i:>3}. ❌  {name:<30} → failed: {e}")
            continue
        tag = "  (blurred preview)" if blurred else ""
        print(f"  {i:>3}. ✓  {name:<30} → {pdf.name}{tag}")

    print(f"\n✅  Done.  PDFs saved to:  {OUTPUT}/")


if __name__ == "__main__":
    main()
