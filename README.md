# generate-certificate

Personal certificate generator for IgniteXT cohorts and bootcamps.

**How you use it:** open `make_certificates.py`, change a few lists at the top, run the file. PDFs for every student land in `output/`.

That's it. No CSV. No command-line flags. No Canva.

---

## Preview

![Sharp preview](preview_sharp.png)

Blurred sample / privacy-preview mode:

![Blurred preview](preview_blurred.png)

---

## One-time setup

```bash
# Python libraries
pip install weasyprint pillow

# System tools for PDF → PNG rendering
# macOS:
brew install poppler pango
# Ubuntu / Debian:
sudo apt install poppler-utils libpango-1.0-0 libpangoft2-1.0-0
```

Clone this repo (or download it), and you're ready.

---

## How to use it

### 1. Open `make_certificates.py` in any editor

The top of the file looks like this (comments trimmed here):

```python
# ─── Cohort-wide settings (same on every certificate in this run) ───
COHORT_LABEL   = "Cohort N°01 · 2026"          # small label at top-right
COURSE_NAME    = "AI Engineering Cohort"        # the course / bootcamp name
EMPHASIS_WORD  = "Engineering"                   # the one word in orange italic
DURATION       = "2 — Month Live Program"        # line between cobalt bars
ORGANIZATION   = "IgniteXT Student Community"
CERT_TITLE     = "Certificate of Completion"

# ─── Signatures ───
SIG1_NAME = "Sadgun Raj"
SIG1_ROLE = "Program Coordinator"
SIG2_NAME = "Aleti Vivek Reddy"
SIG2_ROLE = "Co-Founder, IgniteXT"

# ─── Students ───
STUDENTS = [
    ("Priya Sharma",    "IGX-AEC-2026-01", "15/01/2027"),
    ("Rohan Kapoor",    "IGX-AEC-2026-02", "15/01/2027"),
    ("Aditi Patel",     "IGX-AEC-2026-03", "15/01/2027"),
    # add more students here, one line each…
]
```

### 2. Edit the lists

- Change `COHORT_LABEL`, `COURSE_NAME`, `EMPHASIS_WORD`, `DURATION` once — they apply to every certificate in the run.
- Add / remove entries in `STUDENTS`. Each entry is `("Name", "Cert ID", "Date")`.
- For a **blurred preview** certificate, add `True` as a 4th element:
  ```python
  ("Chandana Reddy", "IGX-AEC-2026-00", "22/10/2026", True)
  ```

### 3. Run it

```bash
python make_certificates.py
```

```
🎓  Making 3 certificates for: AI Engineering Cohort

    1. ✓  Priya Sharma                 → Priya_Sharma_IGX-AEC-2026-01.pdf
    2. ✓  Rohan Kapoor                 → Rohan_Kapoor_IGX-AEC-2026-02.pdf
    3. ✓  Aditi Patel                  → Aditi_Patel_IGX-AEC-2026-03.pdf

✅  Done.  PDFs saved to:  output/
```

Each student gets a `.pdf` (print-quality) and a `.png` (for WhatsApp / Instagram).

---

## Changing the course or cohort

Same file, same list — just change the cohort-wide values. The design re-applies automatically.

### For a 1-week bootcamp:
```python
COHORT_LABEL  = "Bootcamp Batch 03 · 2026"
COURSE_NAME   = "Agentic AI Bootcamp"
EMPHASIS_WORD = "Agentic"
DURATION      = "1 — Week Intensive Program"
```

### For a workshop:
```python
COHORT_LABEL  = "Workshop · Dec 2026"
COURSE_NAME   = "Prompt Mastery Workshop"
EMPHASIS_WORD = "Mastery"
DURATION      = "3 — Day Intensive"
```

The word in `EMPHASIS_WORD` must appear in `COURSE_NAME` — the script wraps it in orange italic with the hand-drawn underline automatically.

---

## Changing the look

Open `make_certificates.py` and find the CSS color variables near the top of the `TEMPLATE` string:

```css
:root {
  --cream:    #F5EFE4;   /* background */
  --ink:      #111111;   /* main text */
  --cobalt:   #2B4EFF;   /* primary accent */
  --orange:   #E85D2F;   /* emphasis accent */
  --charcoal: #4A4A48;   /* secondary text */
}
```

Change any one, re-run, every certificate re-colors.

---

## Changing the logo or signatures

Replace the PNGs in `assets/` (keep the same filenames):

```
assets/
├── ignitext_logo.png
├── sig_sadgun.png
└── sig_vivek.png
```

Also update `SIG1_NAME` / `SIG1_ROLE` / `SIG2_NAME` / `SIG2_ROLE` in the editable section of `make_certificates.py` to match.

---

## Bonus: no-install option

If you can't run Python right now, open `certificate_EDIT_ME.html` instead. It's a single file with the logo and signatures embedded. Edit the placeholders in a text editor, open in Chrome, print to PDF (Landscape · A4 · Margins None · ✅ Background graphics).

---

## Repository layout

```
generate-certificate/
├── make_certificates.py       ← THE file you edit and run
├── assets/
│   ├── ignitext_logo.png
│   ├── sig_sadgun.png
│   └── sig_vivek.png
├── certificate_EDIT_ME.html   ← no-install bonus path
├── preview_sharp.png
├── preview_blurred.png
├── README.md
└── .gitignore
```

---

## Suggested certificate-ID scheme

```
IGX-<COURSE>-<YEAR>-<SEQ>

AEC = AI Engineering Cohort
ABC = Agentic AI Bootcamp
WFC = AI Filmmaking Cohort
...

Examples:
  IGX-AEC-2026-01
  IGX-ABC-2027-15
```

Keep a master sheet (Google Sheet / Notion / Airtable) tracking issued IDs so none get reused.

---

## Design details

- **Palette**: warm cream background (`#F5EFE4`), deep ink (`#111111`), electric cobalt (`#2B4EFF`), burnt orange emphasis (`#E85D2F`).
- **Typography**: Fraunces (editorial serif) for the headline + course name, Inter for body, JetBrains Mono for labels.
- **Background layers** (all low-opacity, stacked):
  - Subtle dot grid
  - Giant cobalt "AI" bottom-right + smaller tilted orange "AI" top-left
  - Vertical code snippets on both margins (LangChain + LangGraph)
  - Italic tech-word watermarks: RAG · LLM · Transformer · Agent
  - Code brackets in all four corners: `{` `}` `</>` `#!/`
  - Scattered cobalt + orange nodes (neural-graph feel)
- **Course name**: the word named in `EMPHASIS_WORD` is wrapped in `<span class="emph">…</span>`, which renders orange italic with a hand-drawn cobalt underline — same treatment as the "real" word on the launch poster.

---

Made for [IgniteXT](https://github.com/vvvvvivekkk) by [@wikibyvivek](https://instagram.com/wikibyvivek) · 2026
