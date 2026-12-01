#!/usr/bin/env python3
"""
IgniteXT Certificate Generator
------------------------------
Generates completion certificates from a template.

USAGE — single certificate:
  python generate.py \
      --name "Priya Sharma" \
      --cert-id "IGX-AEC-2026-01" \
      --date "15/12/2026" \
      --course "AI Engineering Cohort" \
      --emphasis "Engineering" \
      --duration "2 — Month Live Program" \
      --cohort "Cohort N°01 · 2026"

USAGE — batch from CSV:
  python generate.py --csv students.csv

CSV COLUMNS (headers required):
  name, cert_id, date, course, emphasis, duration, cohort, blur
    - name      : full student name (string)
    - cert_id   : IGX-AEC-2026-01, IGX-ABC-2026-07, etc. (string)
    - date      : "22/10/2026" (string, free-form)
    - course    : "AI Engineering Cohort" (the course name)
    - emphasis  : the one word in the course name to render in orange italic
                  (must appear in `course`); use "" for no emphasis
    - duration  : "2 — Month Live Program", "1 — Week Intensive Program", etc.
    - cohort   : "Cohort N°01 · 2026" (the small cohort label at top)
    - blur      : "true"/"false" — whether to blur the name (for sample/preview certs)

Output: PDF + PNG per student in ./output/
        Filenames are sanitized: Priya_Sharma_IGX-AEC-2026-01.pdf / .png
"""

import argparse
import csv
import os
import re
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

# ─── Defaults ─────────────────────────────────────────────────
HERE = Path(__file__).parent.resolve()
TEMPLATE_PATH = HERE / "template.html"
ASSETS = HERE / "assets"
OUTPUT = HERE / "output"
OUTPUT.mkdir(parents=True, exist_ok=True)

DEFAULT_LOGO = ASSETS / "ignitext_logo.png"
DEFAULT_SIG1 = ASSETS / "sig_sadgun.png"
DEFAULT_SIG2 = ASSETS / "sig_vivek.png"

DEFAULT_ORGANIZATION = "IgniteXT Student Community"
DEFAULT_SIG1_NAME = "Sadgun Raj"
DEFAULT_SIG1_ROLE = "Program Coordinator"
DEFAULT_SIG2_NAME = "Aleti Vivek Reddy"
DEFAULT_SIG2_ROLE = "Co-Founder, IgniteXT"
DEFAULT_CERT_TITLE = "Certificate of Completion"
DEFAULT_PRESENTED_TO_LINE = "This certificate is proudly presented to"
DEFAULT_COMPLETING_LINE = "For successfully completing the"


# ─── Name rendering ───────────────────────────────────────────
def render_name_png(text: str, blurred: bool, out_path: Path) -> None:
    """Render the student name as a transparent-bg PNG, optionally blurred."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter

    # Pick a serif font that exists on this system
    font_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/Library/Fonts/Times New Roman Bold.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
        "C:/Windows/Fonts/timesbd.ttf",
    ]
    font_path = next((p for p in font_candidates if os.path.exists(p)), None)
    if font_path is None:
        raise RuntimeError(
            "No serif font found. Install a serif TTF or edit font_candidates."
        )

    # Dynamically size the canvas to the text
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


# ─── Template filling ─────────────────────────────────────────
def build_course_html(course: str, emphasis: str) -> str:
    """Wrap the `emphasis` word in orange italic + hand-drawn underline."""
    if not emphasis or emphasis not in course:
        return course
    before, _, after = course.partition(emphasis)
    return f'{before}<span class="emph">{emphasis}</span>{after}'


def file_uri(p: Path) -> str:
    return "file://" + str(p.resolve())


def fill_template(template: str, mapping: dict) -> str:
    out = template
    for key, val in mapping.items():
        out = out.replace("{{" + key + "}}", str(val))
    return out


def generate_one(
    *,
    name: str,
    cert_id: str,
    date: str,
    course: str,
    emphasis: str = "",
    duration: str = "2 — Month Live Program",
    cohort: str = "Cohort N°01 · 2026",
    organization: str = DEFAULT_ORGANIZATION,
    sig1_name: str = DEFAULT_SIG1_NAME,
    sig1_role: str = DEFAULT_SIG1_ROLE,
    sig2_name: str = DEFAULT_SIG2_NAME,
    sig2_role: str = DEFAULT_SIG2_ROLE,
    cert_title: str = DEFAULT_CERT_TITLE,
    blur_name: bool = False,
    logo_path: Path = DEFAULT_LOGO,
    sig1_path: Path = DEFAULT_SIG1,
    sig2_path: Path = DEFAULT_SIG2,
) -> tuple[Path, Path]:
    """Generate a single certificate PDF + PNG. Returns (pdf_path, png_path)."""
    from weasyprint import HTML

    safe_name = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")
    base = OUTPUT / f"{safe_name}_{cert_id}"
    pdf_path = base.with_suffix(".pdf")
    png_path = base.parent / f"{base.name}-1.png"

    # Build the name image (blurred or sharp)
    name_png = base.parent / f"_name_{safe_name}_{cert_id}.png"
    render_name_png(name, blur_name, name_png)

    name_block = (
        f'<img src="{file_uri(name_png)}" alt="{name}" class="name-img">'
    )

    mapping = {
        "LOGO_PATH": file_uri(logo_path),
        "SIG1_PATH": file_uri(sig1_path),
        "SIG2_PATH": file_uri(sig2_path),
        "SIG1_NAME": sig1_name,
        "SIG1_ROLE": sig1_role,
        "SIG2_NAME": sig2_name,
        "SIG2_ROLE": sig2_role,
        "ORGANIZATION": organization,
        "CERT_TITLE": cert_title,
        "PRESENTED_TO_LINE": DEFAULT_PRESENTED_TO_LINE,
        "COMPLETING_LINE": DEFAULT_COMPLETING_LINE,
        "COHORT_LABEL": cohort,
        "STUDENT_NAME": name,
        "NAME_BLOCK": name_block,
        "COURSE_NAME_HTML": build_course_html(course, emphasis),
        "DURATION": duration,
        "CERT_ID": cert_id,
        "DATE": date,
    }

    template_html = TEMPLATE_PATH.read_text(encoding="utf-8")
    final_html = fill_template(template_html, mapping)

    # Write a temp HTML next to the output (helps debug)
    tmp_html = base.with_suffix(".html")
    tmp_html.write_text(final_html, encoding="utf-8")

    # Render PDF
    HTML(string=final_html, base_url=str(HERE)).write_pdf(
        pdf_path, presentational_hints=True
    )

    # Render PNG (uses pdftoppm from poppler — install poppler if missing)
    rc = os.system(
        f'pdftoppm -r 200 -png "{pdf_path}" "{base.with_suffix("")}" >/dev/null 2>&1'
    )
    if rc != 0:
        print(
            f"  ⚠️  Could not render PNG (install poppler: `brew install poppler` / `apt install poppler-utils`)"
        )

    # Keep the name PNG — someone may want to re-use it; comment out to clean up
    # name_png.unlink(missing_ok=True)
    tmp_html.unlink(missing_ok=True)

    return pdf_path, png_path


# ─── CLI ──────────────────────────────────────────────────────
def main():
    p = argparse.ArgumentParser(
        description="Generate certificates from the IgniteXT template.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("--csv", help="Path to a CSV file for batch mode")
    # Single-cert mode fields
    p.add_argument("--name")
    p.add_argument("--cert-id", default="IGX-AEC-2026-00")
    p.add_argument("--date", default="22/10/2026")
    p.add_argument("--course", default="AI Engineering Cohort")
    p.add_argument("--emphasis", default="Engineering")
    p.add_argument("--duration", default="2 — Month Live Program")
    p.add_argument("--cohort", default="Cohort N°01 · 2026")
    p.add_argument("--organization", default=DEFAULT_ORGANIZATION)
    p.add_argument("--sig1-name", default=DEFAULT_SIG1_NAME)
    p.add_argument("--sig1-role", default=DEFAULT_SIG1_ROLE)
    p.add_argument("--sig2-name", default=DEFAULT_SIG2_NAME)
    p.add_argument("--sig2-role", default=DEFAULT_SIG2_ROLE)
    p.add_argument("--blur", action="store_true", help="Blur the name (for preview)")

    args = p.parse_args()

    if args.csv:
        rows = list(csv.DictReader(open(args.csv, newline="", encoding="utf-8")))
        if not rows:
            print("CSV is empty.")
            sys.exit(1)
        print(f"Generating {len(rows)} certificates from {args.csv}…\n")
        for i, row in enumerate(rows, 1):
            name = row["name"].strip()
            cert_id = row["cert_id"].strip()
            blur = str(row.get("blur", "")).strip().lower() in {"true", "1", "yes", "y"}
            pdf, png = generate_one(
                name=name,
                cert_id=cert_id,
                date=row["date"].strip(),
                course=row.get("course", args.course).strip() or args.course,
                emphasis=row.get("emphasis", args.emphasis).strip(),
                duration=row.get("duration", args.duration).strip() or args.duration,
                cohort=row.get("cohort", args.cohort).strip() or args.cohort,
                blur_name=blur,
            )
            tag = " (blurred)" if blur else ""
            print(f"  {i:>3}. {name:<28} → {pdf.name}{tag}")
        print(f"\nDone. {len(rows)} certificates written to {OUTPUT}/")
    else:
        if not args.name:
            p.error("Either --csv OR --name is required.")
        pdf, png = generate_one(
            name=args.name,
            cert_id=args.cert_id,
            date=args.date,
            course=args.course,
            emphasis=args.emphasis,
            duration=args.duration,
            cohort=args.cohort,
            organization=args.organization,
            sig1_name=args.sig1_name,
            sig1_role=args.sig1_role,
            sig2_name=args.sig2_name,
            sig2_role=args.sig2_role,
            blur_name=args.blur,
        )
        print(f"✅ PDF: {pdf}")
        print(f"🖼️  PNG: {png}")


if __name__ == "__main__":
    main()
