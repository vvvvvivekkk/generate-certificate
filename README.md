# generate-certificate

A fast, editable certificate generator for IgniteXT cohorts and bootcamps — print-quality, clickable links, pixel-perfect theme, zero manual editing in Canva.

Built around a single HTML template you can either:

- **Edit by hand** (the no-install path — just change text in a file, open in Chrome, print to PDF), or
- **Batch-generate** with a Python script + a CSV of students.

Both paths produce the same editorial cream / cobalt / orange theme.

---

## Preview

Sharp (real) certificate:

![Sharp preview](preview_sharp.png)

Blurred (sample / privacy preview) certificate:

![Blurred preview](preview_blurred.png)

---

## Two ways to use

### Option A — No install (edit a file, print to PDF)

Use `certificate_EDIT_ME.html`. Logo and signatures are embedded, so it's one self-contained file.

1. Copy `certificate_EDIT_ME.html` and rename to e.g. `priya_sharma_cert.html`.
2. Open in any text editor (VS Code, Notepad, TextEdit).
3. Find each line marked with `<<<EDIT>>>` and change the text.
4. Save.
5. Open in Google Chrome, press `Ctrl+P` / `Cmd+P`.
6. Choose **Save as PDF** with:
   - Layout: **Landscape**
   - Paper: **A4**
   - Margins: **None**
   - ✅ **Background graphics** (critical — otherwise the cream + AI/code decorations won't print)

**Fields you can change** (all marked `<<<EDIT>>>` in the file):

| Field              | Example                        |
|--------------------|--------------------------------|
| Cohort label       | `Cohort N°01 · 2026`          |
| Organization       | `IgniteXT Student Community`  |
| Certificate title  | `Certificate of Completion`   |
| Intro line         | `This certificate is proudly presented to` |
| **Student name**   | `Chandana Reddy` (add class `blur` for sample certs) |
| Course name        | `AI <span class="emph">Engineering</span> Cohort` (wrap one word for the orange italic + underline) |
| Duration           | `2 — Month Live Program`      |
| "Conducted by" org | `IgniteXT Student Community`  |
| Certificate ID     | `IGX-AEC-2026-01`             |
| Both signatories   | name + role for each          |
| Completion date    | `22 / 10 / 2026`              |

**Blur the name** (for sample/preview certs): change
```html
<div class="name">Chandana Reddy</div>
```
to
```html
<div class="name blur">Chandana Reddy</div>
```

**Change the color theme**: edit the CSS variables near the top of `<style>`:
```css
--cream:    #F5EFE4;
--ink:      #111111;
--cobalt:   #2B4EFF;   /* primary accent */
--orange:   #E85D2F;   /* emphasis accent */
--charcoal: #4A4A48;
```

---

### Option B — Batch generate from CSV

Use `generate.py` + `template.html` + `students.csv`. Produces PDF + PNG per student.

**Install**
```bash
pip install weasyprint pillow

# macOS:
brew install poppler pango
# Ubuntu / Debian:
sudo apt install poppler-utils libpango-1.0-0 libpangoft2-1.0-0
```

**Run one certificate**
```bash
python generate.py \
    --name     "Priya Sharma" \
    --cert-id  "IGX-AEC-2026-01" \
    --date     "15/01/2027" \
    --course   "AI Engineering Cohort" \
    --emphasis "Engineering" \
    --duration "2 — Month Live Program" \
    --cohort   "Cohort N°01 · 2026"
```

**Run a whole batch** — edit `students.csv` then:
```bash
python generate.py --csv students.csv
```

Output goes to `./output/<Name>_<CertID>.pdf` and `.png`.

**CSV columns** (headers required):

| Column    | Example                     |
|-----------|-----------------------------|
| `name`    | `Priya Sharma`              |
| `cert_id` | `IGX-AEC-2026-01`           |
| `date`    | `15/01/2027`                |
| `course`  | `AI Engineering Cohort`     |
| `emphasis`| `Engineering`               |
| `duration`| `2 — Month Live Program`    |
| `cohort`  | `Cohort N°01 · 2026`        |
| `blur`    | `true` / `false`            |

Proven across course types — same template handles both the AI Engineering Cohort (2-month) and Agentic AI Bootcamp (1-week) with just CSV changes.

---

## Repository layout

```
generate-certificate/
├── certificate_EDIT_ME.html   ← standalone no-install editable certificate
├── template.html              ← template used by the Python generator
├── generate.py                ← batch + single-cert CLI
├── students.csv               ← example batch input
├── assets/
│   ├── ignitext_logo.png
│   ├── sig_sadgun.png
│   └── sig_vivek.png
├── preview_sharp.png          ← what a real cert looks like
├── preview_blurred.png        ← what a sample/preview cert looks like
└── README.md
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
- **Course name**: one word is wrapped in `<span class="emph">…</span>`, which gives it the orange italic + hand-drawn cobalt underline (same treatment as the "real" word on the launch poster).

---

Made for [IgniteXT](https://github.com/vvvvvivekkk) by [@wikibyvivek](https://instagram.com/wikibyvivek) · 2026
