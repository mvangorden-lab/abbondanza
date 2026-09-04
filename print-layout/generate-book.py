#!/usr/bin/env python3
"""
generate-book.py — Abbondanza Family Cookbook print-ready HTML generator
Run: python3 generate-book.py
Output: book.html in the same directory
"""

import json
import os
import html as html_module
import sys
import pathlib

# ── Paths ───────────────────────────────────────────────────────────────────
BASE    = pathlib.Path('/home/marcus/.openclaw/workspace/projects/abbondanza')
LAYOUT  = BASE / 'print-layout'
RECIPES = BASE / 'recipes-final'
OCR_SRC = BASE / 'ocr' / 'collated-recipes.json'
OUT     = LAYOUT / 'book.html'

# ── Load image mapping from OCR source ──────────────────────────────────────
image_map = {}
try:
    ocr_raw = json.loads(OCR_SRC.read_text())
    for entry in ocr_raw:
        rid = entry.get('recipe_id')
        pages = entry.get('pages') or []
        if rid and pages:
            image_map[rid] = pages
except Exception as e:
    print(f'⚠  Could not load OCR image map: {e}', file=sys.stderr)

# ── Load recipe JSONs ────────────────────────────────────────────────────────
recipes = []
for jf in sorted(RECIPES.glob('r*.json')):
    try:
        r = json.loads(jf.read_text())
        recipes.append(r)
    except Exception as e:
        print(f'⚠  skip {jf.name}: {e}', file=sys.stderr)

print(f'Loaded {len(recipes)} recipes', file=sys.stderr)

# ── Normalize categories ─────────────────────────────────────────────────────
CAT_NORM = {
    'cookies': 'Cookies',
    'cakes':   'Cakes',
    'breads':  'Breads',
    'pies':    'Pies',
    'pastries':'Pastries',
    'savory':  'Savory',
    'dessert': 'Other',
    'other':   'Other',
}
CAT_ORDER = ['Cookies', 'Cakes', 'Breads', 'Pies', 'Pastries', 'Savory', 'Other']

for r in recipes:
    raw = (r.get('category') or 'other').strip().lower()
    r['_cat'] = CAT_NORM.get(raw, 'Other')

# ── TOC and page numbering ───────────────────────────────────────────────────
toc = {c: [] for c in CAT_ORDER}
page_num = {}
# front matter: cover=1, dedication=2, toc=3-4, qr=5; recipes start at 6
counter = 6
for r in recipes:
    page_num[r['recipe_id']] = counter
    toc[r['_cat']].append(r)
    counter += 2

# ── Helper functions ─────────────────────────────────────────────────────────
def esc(s):
    if s is None:
        return ''
    return html_module.escape(str(s))

def img_rel(filename):
    return f'../../images/{filename}'

def recipe_images_html(rid):
    pages = image_map.get(rid, [])
    if not pages:
        return '<div class="scan-placeholder">Original scan image</div>'
    tags = []
    for fname in pages:
        tags.append(
            f'<img src="{img_rel(esc(fname))}" '
            f'alt="Original handwritten recipe card" class="scan-img" '
            f'loading="lazy" />'
        )
    return '\n      '.join(tags)

def ingredients_html(items):
    if not items:
        return '<p class="empty-note">—</p>'
    lis = ''.join(f'\n        <li>{esc(i)}</li>' for i in items)
    return f'<ul class="ingredient-list">{lis}\n      </ul>'

def instructions_html(steps):
    if not steps:
        return '<p class="empty-note">—</p>'
    lis = ''.join(f'\n        <li>{esc(s)}</li>' for s in steps)
    return f'<ol class="method-list">{lis}\n      </ol>'

def nonna_note_html(note):
    if not note:
        return ''
    return f'''
      <aside class="nonna-note">
        <span class="nonna-icon">♥</span>
        <p>{esc(note)}</p>
      </aside>'''

def meta_row_html(r):
    parts = []
    if r.get('servings'):  parts.append(f'<span>{esc(r["servings"])}</span>')
    if r.get('prep_time'): parts.append(f'<span>Prep: {esc(r["prep_time"])}</span>')
    if r.get('cook_time'): parts.append(f'<span>Cook: {esc(r["cook_time"])}</span>')
    if not parts:
        return ''
    return f'<div class="meta-row">{"".join(parts)}</div>'

# ── Page builders ────────────────────────────────────────────────────────────
def build_cover():
    return '''\
  <section class="book-page cover-page" aria-label="Cover">
    <div class="cover-ornament-ring ring1"></div>
    <div class="cover-ornament-ring ring2"></div>
    <div class="cover-inner">
      <p class="cover-kicker">Famiglia Abbondanza</p>
      <h1 class="cover-title">Abbondanza!</h1>
      <p class="cover-subtitle">A Family Cookbook</p>
      <div class="cover-divider"></div>
      <p class="cover-note">Collected from handwritten recipe cards, stained notebook pages,
      and the loving memory of three generations gathered around the family table.
      In Italian and English — for the ones who carry the flavors forward.</p>
      <div class="cover-stats">
        <span>183 recipes</span>
        <span>Italian &amp; English</span>
        <span>For generations to come</span>
      </div>
    </div>
  </section>'''

def build_dedication():
    return '''\
  <section class="book-page dedication-page" aria-label="Dedication">
    <div class="dedication-inner">
      <div class="dedication-divider"></div>
      <blockquote>To our family, with love.</blockquote>
      <div class="dedication-divider"></div>
      <p>These recipes were written by hand, sometimes in a hurry, often with flour on the card.
      They traveled across an ocean and through decades of Sunday kitchens.
      May they keep traveling — in your hands, and in theirs.</p>
    </div>
  </section>'''

def build_toc():
    sections = ''
    for cat in CAT_ORDER:
        entries = toc[cat]
        if not entries:
            continue
        entry_html = ''
        for r in entries:
            pg = page_num.get(r['recipe_id'], '')
            entry_html += (
                f'\n        <div class="toc-entry">'
                f'<span class="toc-entry-title">{esc(r.get("english_title",""))}</span>'
                f'<span class="toc-entry-page">{pg}</span>'
                f'</div>'
            )
        sections += f'''
    <div class="toc-section">
      <h3 class="toc-section-title">{esc(cat)}</h3>
      <div class="toc-entries">{entry_html}
      </div>
    </div>'''

    return f'''\
  <section class="book-page" aria-label="Table of Contents">
    <p class="recipe-eyebrow" style="margin-bottom:8px;">Contents</p>
    <h2 class="toc-page-title">Table of Contents</h2>
    <p class="toc-intro">Organized like a family meal — from cookies and cakes
    to breads, pastries, and the savory dishes that made Sunday afternoons smell like home.</p>
    {sections}
  </section>'''

def build_qr():
    return '''\
  <section class="book-page qr-page" aria-label="Talk to Nonna Forno">
    <div class="qr-inner">
      <h2 class="qr-title">Talk to Nonna Forno!</h2>
      <p class="qr-desc">The Abbondanza family cookbook is also a living archive.
      Scan the code below to chat with Nonna Forno &#8212; an AI keeper of these recipes
      who can answer questions, tell stories, and help you find exactly what you&#8217;re looking for.
      The book lives on the page. The family lives at the link.</p>
      <div class="qr-box">
        <img src="abbondanza-qr.png" alt="QR code linking to abbondanza.app" />
      </div>
      <p class="qr-url">abbondanza.app</p>
    </div>
  </section>'''

def build_recipe(r):
    rid      = r.get('recipe_id', '')
    cat      = r.get('_cat', '')
    eng      = r.get('english_title', '')
    orig     = r.get('original_title', '') or eng
    ital     = r.get('italian_transcription') or r.get('original_text') or ''
    note     = r.get('nonna_notes', '')
    desc     = r.get('description', '')
    ings     = r.get('ingredients') or []
    steps    = r.get('instructions') or []
    pg_left  = page_num.get(rid, '–')
    pg_right = (pg_left + 1) if isinstance(pg_left, int) else '–'

    desc_html = f'\n      <p class="recipe-description">{esc(desc)}</p>' if desc else ''
    ital_html = esc(ital) if ital else '—'

    return f'''\
  <section class="recipe-spread" id="{esc(rid)}" aria-label="{esc(eng)}">

    <!-- ── LEFT PAGE: scan + Italian ── -->
    <article class="recipe-left">
      <header class="folio">
        <span>Abbondanza</span>
        <span>{esc(cat)}</span>
      </header>
      <div class="recipe-title-block">
        <p class="recipe-eyebrow">Ricetta Originale</p>
        <h2 class="recipe-title">{esc(orig)}</h2>
        <p class="recipe-meta">{esc(rid.upper())} · Original handwritten card</p>
      </div>
      <div class="scan-card">
        {recipe_images_html(rid)}
      </div>
      <h3 class="section-heading">Trascrizione</h3>
      <p class="italian-text">{ital_html}</p>
      {nonna_note_html(note)}
    </article>

    <!-- ── RIGHT PAGE: English recipe + photo matte ── -->
    <article class="recipe-right">
      <header class="folio">
        <span>English Recipe</span>
        <span>{pg_right}</span>
      </header>
      <div class="recipe-title-block">
        <p class="recipe-eyebrow">English Adaptation</p>
        <h2 class="recipe-title">{esc(eng)}</h2>
        <p class="recipe-meta">{esc(cat)}</p>
      </div>
      {desc_html}
      {meta_row_html(r)}
      <h3 class="section-heading">Ingredients</h3>
      {ingredients_html(ings)}
      <h3 class="section-heading">Method</h3>
      {instructions_html(steps)}
      <div class="photo-matte">
        <div class="photo-matte-inner">
          <div class="photo-matte-icon">&#128247;</div>
          <span class="photo-matte-label">Your Photo Here</span>
          <p class="photo-matte-hint">Glue or tape a photo of your finished dish here
          — or snap one and keep it for the family archive.</p>
        </div>
      </div>
    </article>

  </section>'''

# ── CSS ──────────────────────────────────────────────────────────────────────
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;0,700;1,400;1,600&family=Source+Serif+4:ital,wght@0,400;0,500;0,600;1,400&family=Inter:wght@400;500;600&display=swap');

:root {
  --terracotta:  #C65D3E;
  --terra-deep:  #8c3620;
  --olive:       #6B7F3B;
  --olive-soft:  #8a9e5a;
  --cream:       #F5F0E8;
  --parchment:   #EDE4D0;
  --paper:       #FAF7F2;
  --ink:         #2C1810;
  --muted:       #6B5B50;
  --line:        #C9B598;
  --gold:        #B8925A;
  --shadow:      rgba(44, 24, 16, 0.13);
}

*, *::before, *::after { box-sizing: border-box; }

html { background: #B8925A; }

body {
  margin: 0; padding: 0;
  font-family: 'Source Serif 4', Georgia, serif;
  font-size: 11pt;
  color: var(--ink);
  background: #C4A97A;
  line-height: 1.65;
}

/* ── Screen wrapper ─────────────────────────────────────────── */
.book-wrapper {
  width: min(1380px, calc(100vw - 32px));
  margin: 28px auto 60px;
  display: flex;
  flex-direction: column;
  gap: 22px;
}

/* ── Single full-page sections ──────────────────────────────── */
.book-page {
  background: var(--cream);
  border: 1px solid rgba(139, 54, 32, 0.14);
  box-shadow: 0 12px 32px var(--shadow);
  min-height: 11in;
  width: 8.5in;
  max-width: 100%;
  margin: 0 auto;
  position: relative;
  overflow: hidden;
  padding: 0.65in 0.70in 0.70in;
}

/* ── Two-page spread ────────────────────────────────────────── */
.recipe-spread {
  display: grid;
  grid-template-columns: 1fr 1fr;
  max-width: 17in;
  width: 100%;
  margin: 0 auto;
  box-shadow: 0 12px 32px var(--shadow);
  border: 1px solid rgba(139, 54, 32, 0.14);
}

.recipe-left, .recipe-right {
  min-height: 11in;
  padding: 0.60in 0.55in 0.65in;
  position: relative;
}

.recipe-left {
  background: linear-gradient(180deg, rgba(255,255,255,0.35) 0%, rgba(255,255,255,0.10) 100%), var(--cream);
  border-right: 0.5pt solid var(--line);
}

.recipe-right {
  background: linear-gradient(180deg, rgba(255,255,255,0.60) 0%, rgba(255,255,255,0.22) 100%), var(--paper);
}

/* ── Folio ──────────────────────────────────────────────────── */
.folio {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 0.5pt solid var(--line);
  padding-bottom: 0.13in;
  margin-bottom: 0.24in;
  font-family: 'Inter', sans-serif;
  font-size: 7pt;
  text-transform: uppercase;
  letter-spacing: 0.14em;
  color: var(--muted);
}

/* ── Cover ──────────────────────────────────────────────────── */
.cover-page {
  background:
    radial-gradient(ellipse at 50% 8%, rgba(184,146,90,0.22) 0%, transparent 44%),
    linear-gradient(180deg, #f8f2e4 0%, #eeddc4 100%);
  display: flex; align-items: center; justify-content: center;
}

.cover-inner {
  text-align: center;
  max-width: 6.2in;
  padding: 0.68in 0.52in;
  border: 0.5pt solid rgba(107, 127, 59, 0.26);
  background: rgba(255,253,248,0.60);
  backdrop-filter: blur(3px);
}

.cover-ornament-ring {
  position: absolute;
  border-radius: 50%;
  border: 0.5pt solid rgba(184,146,90,0.32);
}
.cover-ornament-ring.ring1 { width: 300px; height: 300px; top: -130px; left: 50%; transform: translateX(-50%); }
.cover-ornament-ring.ring2 { width: 300px; height: 300px; bottom: -130px; left: 50%; transform: translateX(-50%); }

.cover-kicker {
  font-family: 'Inter', sans-serif;
  text-transform: uppercase;
  letter-spacing: 0.20em;
  font-size: 8pt;
  color: var(--terra-deep);
  margin: 0 0 16px;
}

.cover-title {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 84pt;
  font-weight: 700;
  line-height: 0.90;
  color: var(--terra-deep);
  margin: 0 0 14px;
}

.cover-subtitle {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 16pt;
  font-style: italic;
  color: var(--olive);
  margin: 0 0 26px;
}

.cover-divider {
  width: 100px; height: 0.5pt;
  background: linear-gradient(90deg, transparent, var(--gold), transparent);
  margin: 0 auto 20px;
}

.cover-note {
  font-size: 10pt; color: var(--muted); line-height: 1.7;
  max-width: 4.4in; margin: 0 auto 26px;
}

.cover-stats {
  display: flex; justify-content: center; gap: 12px; flex-wrap: wrap;
}
.cover-stats span {
  font-family: 'Inter', sans-serif; font-size: 7.5pt; color: var(--olive);
  border: 0.5pt solid rgba(107,127,59,0.24); padding: 5px 9px;
  background: rgba(255,255,255,0.4);
}

/* ── Dedication ─────────────────────────────────────────────── */
.dedication-page { display: flex; align-items: center; justify-content: center; }
.dedication-inner { max-width: 5in; text-align: center; }
.dedication-inner blockquote {
  font-family: 'Playfair Display', Georgia, serif;
  font-style: italic; font-size: 20pt;
  color: var(--terra-deep);
  border: none; margin: 0 0 18px; padding: 0; line-height: 1.5;
}
.dedication-inner p { font-size: 10.5pt; color: var(--muted); line-height: 1.75; }
.dedication-divider {
  width: 70px; height: 0.5pt;
  background: linear-gradient(90deg, transparent, var(--gold), transparent);
  margin: 18px auto;
}

/* ── TOC ────────────────────────────────────────────────────── */
.toc-page-title {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 30pt; font-weight: 600; color: var(--terra-deep);
  margin: 0 0 6px; line-height: 1;
}
.toc-intro {
  font-size: 9pt; color: var(--muted); margin: 0 0 24px; max-width: 5in;
}
.toc-section {
  border-top: 0.5pt solid var(--line); padding-top: 10px; margin-bottom: 18px;
}
.toc-section-title {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 11pt; font-weight: 600; color: var(--olive);
  margin: 0 0 7px; text-transform: uppercase; letter-spacing: 0.07em;
}
.toc-entries { columns: 2; column-gap: 0.36in; }
.toc-entry {
  display: flex; justify-content: space-between; gap: 8px;
  padding-bottom: 4px;
  border-bottom: 0.5pt dotted rgba(201,181,152,0.5);
  margin-bottom: 4px;
  break-inside: avoid; font-size: 8.5pt;
}
.toc-entry-title { flex: 1; }
.toc-entry-page { color: var(--muted); font-family: 'Inter', sans-serif; font-size: 8pt; white-space: nowrap; }

/* ── QR page ────────────────────────────────────────────────── */
.qr-page { display: flex; align-items: center; justify-content: center; }
.qr-inner { max-width: 5in; text-align: center; }
.qr-title {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 28pt; font-weight: 600; color: var(--terra-deep); margin: 0 0 12px;
}
.qr-desc { font-size: 10.5pt; line-height: 1.75; color: var(--muted); margin: 0 0 26px; }
.qr-box {
  width: 190px; height: 190px;
  margin: 0 auto 16px;
  border: 1pt solid rgba(107,127,59,0.36);
  display: flex; align-items: center; justify-content: center;
  background: white; padding: 10px;
}
.qr-box img { width: 100%; height: 100%; object-fit: contain; }
.qr-url { font-family: 'Inter', sans-serif; font-size: 9pt; color: var(--olive); letter-spacing: 0.06em; }

/* ── Recipe content ─────────────────────────────────────────── */
.recipe-title-block { margin-bottom: 0.20in; }

.recipe-eyebrow {
  font-family: 'Inter', sans-serif; font-size: 7pt;
  text-transform: uppercase; letter-spacing: 0.17em;
  color: var(--terra-deep); margin: 0 0 5px;
}

.recipe-title {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 22pt; font-weight: 700; line-height: 1.1;
  color: var(--terra-deep); margin: 0 0 5px;
}

.recipe-meta {
  font-size: 7.5pt; color: var(--muted); font-family: 'Inter', sans-serif;
}

.scan-card {
  border: 0.5pt solid rgba(184,146,90,0.45);
  background: #f4ead8; padding: 9px; margin-bottom: 0.20in;
  box-shadow: inset 0 0 0 1pt rgba(255,255,255,0.55);
}

.scan-img {
  display: block; width: 100%; height: auto; object-fit: cover;
}
.scan-img + .scan-img { margin-top: 7px; }

.scan-placeholder {
  aspect-ratio: 4/3;
  background: linear-gradient(160deg, #ede0c8, #d9c5a2);
  display: flex; align-items: center; justify-content: center;
  font-family: 'Inter', sans-serif; font-size: 7.5pt;
  text-transform: uppercase; letter-spacing: 0.10em;
  color: rgba(44,24,16,0.45);
  border: 0.5pt dashed rgba(44,24,16,0.28);
}

.scan-caption { font-size: 7pt; color: var(--muted); margin: 5px 0 0; font-style: italic; }

.section-heading {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 10.5pt; font-weight: 600; color: var(--olive);
  border-top: 0.5pt solid var(--line); padding-top: 7px; margin: 0 0 8px;
}

.italian-text { font-style: italic; font-size: 9pt; line-height: 1.75; color: var(--ink); }

.ingredient-list { margin: 0 0 12px; padding-left: 1.1em; font-size: 9pt; }
.ingredient-list li { margin-bottom: 2px; }

.recipe-description { font-style: italic; font-size: 9pt; color: var(--muted); margin: 0 0 10px; line-height: 1.6; }

.method-list { margin: 0 0 12px; padding-left: 1.3em; font-size: 9pt; }
.method-list li { margin-bottom: 5px; line-height: 1.55; }

.meta-row {
  display: flex; gap: 10px; flex-wrap: wrap;
  font-family: 'Inter', sans-serif; font-size: 7pt; color: var(--muted);
  margin-bottom: 12px;
}
.meta-row span {
  border: 0.5pt solid rgba(107,127,59,0.22); padding: 3px 6px;
  background: rgba(255,255,255,0.4);
}

.nonna-note {
  border-left: 1.5pt solid var(--terracotta);
  padding: 6px 9px; margin: 12px 0 0;
  background: rgba(198,93,62,0.05);
}
.nonna-note .nonna-icon { color: var(--terracotta); font-size: 8.5pt; margin-right: 4px; }
.nonna-note p { margin: 0; font-size: 8pt; color: var(--muted); line-height: 1.55; }

.empty-note { color: var(--muted); font-style: italic; font-size: 8.5pt; }

/* ── Photo matte ────────────────────────────────────────────── */
.photo-matte {
  margin-top: 0.28in;
  border: 1pt solid rgba(107,127,59,0.40); padding: 7px;
  background: rgba(237,228,208,0.28);
}
.photo-matte-inner {
  min-height: 2.5in;
  border: 0.5pt dashed rgba(107,127,59,0.38);
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  text-align: center; padding: 0.20in; gap: 8px;
}
.photo-matte-icon { font-size: 22pt; opacity: 0.25; color: var(--olive); }
.photo-matte-label {
  font-family: 'Inter', sans-serif; text-transform: uppercase;
  letter-spacing: 0.15em; font-size: 7pt; color: var(--terra-deep);
}
.photo-matte-hint { font-size: 7.5pt; color: var(--muted); max-width: 3in; line-height: 1.5; }

/* ── Print ──────────────────────────────────────────────────── */
@page { size: letter; margin: 0; }

@media print {
  html, body { background: white; margin: 0; padding: 0; }
  .book-wrapper { width: 100%; margin: 0; gap: 0; }
  .book-page {
    width: 8.5in; min-height: 11in; max-width: none;
    box-shadow: none; border: none; margin: 0;
    page-break-after: always;
  }
  .recipe-spread {
    max-width: 17in; box-shadow: none; border: none;
    page-break-after: always; page-break-inside: avoid;
  }
  .recipe-left, .recipe-right { min-height: 11in; }
}

/* ── Responsive ─────────────────────────────────────────────── */
@media (max-width: 900px) {
  .book-page { width: 100%; min-height: auto; }
  .recipe-spread { grid-template-columns: 1fr; }
  .recipe-left { border-right: none; border-bottom: 0.5pt solid var(--line); min-height: auto; }
  .recipe-right { min-height: auto; }
  .toc-entries { columns: 1; }
}
"""

# ── Assemble HTML ────────────────────────────────────────────────────────────
parts = [
    f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Abbondanza! A Family Cookbook</title>
  <style>{CSS}</style>
</head>
<body>
<div class="book-wrapper">''',
    build_cover(),
    build_dedication(),
    build_toc(),
    build_qr(),
]

for r in recipes:
    parts.append(build_recipe(r))

parts.append('''
</div></body>
</html>''')

html_out = '\n'.join(parts)
OUT.write_text(html_out, encoding='utf-8')
print(f'✓ Wrote {len(html_out):,} bytes to {OUT}', file=sys.stderr)
print(f'✓ {len(recipes)} recipe spreads', file=sys.stderr)
