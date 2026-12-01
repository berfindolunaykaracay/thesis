#!/usr/bin/env python3
"""
Insert the polymer/clay abbreviation table into the manuscript as Table 1
(advisor request) and shift the existing Tables 1-10 to 2-11.

Also applies the two consistency fixes that the abbreviation list exposes:
  - Table 10 (-> 11) uses "Nylon 6-"; the rest of the manuscript uses PA6.
  - Table 10 (-> 11) caption ends in a period; JMS captions do not.

The new table is cloned from the existing two-column table (Dispersion states)
so borders, widths and cell fonts match the rest of the manuscript exactly.
"""

import re
from copy import deepcopy

from docx import Document
from docx.shared import Pt
from docx.table import Table

DOC = "/Users/berfinkaracay/Downloads/Berfin_MMT_manuscript_draft_v0_2.docx"

CAPTION = ("Table 1 Abbreviations of the polymer matrices and clay fillers "
           "referred to in this study")
CITE_SENTENCE = ("The polymer and clay abbreviations used throughout the manuscript "
                 "are listed in Table 1.")
NOTE_LEAD = "Note. "
NOTE_BODY = ("Blend matrices are denoted with a slash (e.g., PP/PLA, PLA/PBAT). "
             "“Epoxy” without further qualification denotes epoxy systems whose "
             "precise resin chemistry was not specified in the source article.")

# HDPE and PA66 from the working list are omitted: they appear nowhere in the
# body text, tables or figures of this draft.
ROWS = [
    ("Abbreviation", "Full name"),
    ("ABS", "Acrylonitrile–butadiene–styrene"),
    ("DGEAC", "Diglycidyl ester of aliphatic cyclo-type epoxy resin (TDE-85 class)"),
    ("DGEBA", "Diglycidyl ether of bisphenol A (epoxy resin)"),
    ("PA6", "Polyamide 6 (nylon 6)"),
    ("PBAT", "Poly(butylene adipate-co-terephthalate)"),
    ("PCL", "Poly(ε-caprolactone)"),
    ("PLA", "Poly(lactic acid)"),
    ("PMA", "Poly(methyl acrylate)"),
    ("PMMA", "Poly(methyl methacrylate)"),
    ("PP", "Polypropylene"),
    ("PS", "Polystyrene"),
    ("PVP", "Poly(N-vinylpyrrolidone)"),
    ("UP", "Unsaturated polyester"),
    ("Clay / filler", ""),
    ("BNT", "Bentonite"),
    ("HNT", "Halloysite nanotube"),
    ("MMT", "Montmorillonite"),
]
SEPARATOR_ROW = "Clay / filler"


def find_template_table(doc):
    """The 2-column 'Dispersion state' table - same column count as ours."""
    for t in doc.tables:
        if len(t.columns) == 2 and t.rows[0].cells[0].text.strip() == "Dispersion state":
            return t
    raise SystemExit("template table not found")


def set_cell(cell, text, bold=None, italic=None):
    """Write text into a cell, reusing the first run so formatting is preserved."""
    p = cell.paragraphs[0]
    for extra in cell.paragraphs[1:]:
        extra._element.getparent().remove(extra._element)
    if p.runs:
        p.runs[0].text = text
        for extra in p.runs[1:]:
            extra._element.getparent().remove(extra._element)
        run = p.runs[0]
    else:
        run = p.add_run(text)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    return run


def build_table(doc, template):
    tbl = deepcopy(template._tbl)
    new = Table(tbl, template._parent)

    header_xml = deepcopy(new.rows[0]._tr)
    body_xml = deepcopy(new.rows[1]._tr)

    for tr in list(new._tbl.tr_lst):
        new._tbl.remove(tr)
    new._tbl.append(header_xml)
    for _ in range(len(ROWS) - 1):
        new._tbl.append(deepcopy(body_xml))

    for r, (abbr, full) in enumerate(ROWS):
        is_header = r == 0
        is_sep = abbr == SEPARATOR_ROW
        set_cell(new.rows[r].cells[0], abbr,
                 bold=True if is_header else False,
                 italic=True if is_sep else False)
        set_cell(new.rows[r].cells[1], full,
                 bold=True if is_header else False)
    return new


def clone_para_after(anchor, text, bold_lead=None):
    """Insert a paragraph after `anchor`, copying the anchor's formatting."""
    new_p = deepcopy(anchor._p)
    for r in new_p.findall(
            '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r')[1:]:
        new_p.remove(r)
    anchor._p.addnext(new_p)

    from docx.text.paragraph import Paragraph
    para = Paragraph(new_p, anchor._parent)
    if para.runs:
        para.runs[0].text = ""
        run = para.runs[0]
    else:
        run = para.add_run()

    if bold_lead:
        run.text = bold_lead
        run.bold = True
        tail = para.add_run(text)
        tail.bold = False
        tail.italic = False
        tail.font.name = run.font.name
        tail.font.size = run.font.size
    else:
        run.text = text
    return para


def main():
    doc = Document(DOC)

    # ---- 1. shift every "Table N" reference (captions + the one cross-reference)
    pat = re.compile(r"\bTable (\d+)\b")
    bump = lambda m: f"Table {int(m.group(1)) + 1}"

    def fmt(run):
        # None means "inherit", so it is compatible with any explicit value.
        return (run.bold, run.italic, run.underline, run.font.size, run.font.name)

    def compatible(runs):
        for values in zip(*(fmt(r) for r in runs)):
            explicit = {v for v in values if v is not None}
            if len(explicit) > 1:
                return False
        return True

    def merge_runs(p):
        """Collapse a paragraph's runs into the first one when all share formatting."""
        runs = p.runs
        if len(runs) < 2 or not compatible(runs):
            return False
        runs[0].text = "".join(r.text for r in runs)
        for extra in runs[1:]:
            extra._element.getparent().remove(extra._element)
        return True

    shifted = 0
    for p in doc.paragraphs:
        if not pat.search(p.text):
            continue
        if not any(pat.search(r.text) for r in p.runs):
            # number split across runs (e.g. 'Table ' + '10' + ' Design-oriented')
            if not merge_runs(p):
                raise SystemExit(f"'Table N' split across differently formatted runs: {p.text[:70]}")
        for run in p.runs:
            if pat.search(run.text):
                run.text = pat.sub(bump, run.text)
                shifted += 1
    leftovers = [p.text[:70] for p in doc.paragraphs
                 if pat.search(p.text) and not any(pat.search(r.text) for r in p.runs)]
    if leftovers:
        raise SystemExit(f"'Table N' still unrenumbered: {leftovers}")
    print(f"renumbered Table references in {shifted} runs")

    # ---- 2. fix Table 11 caption period + "Nylon 6-" -> PA6
    for p in doc.paragraphs:
        if p.text.strip().startswith("Table 11 Design-oriented"):
            for run in p.runs:
                if run.text.rstrip().endswith("."):
                    run.text = run.text.rstrip().rstrip(".")
                    print("removed trailing period from Table 11 caption")
    # "Nylon 6" is the same material as PA6, which the row already lists, so the
    # duplicated list item is dropped rather than renamed.
    NYLON_FIXES = [
        ("PA6-, epoxy-, Nylon 6-, or DGEBA-based", "PA6-, epoxy-, or DGEBA-based"),
        ("Nylon 6-", "PA6-"),
        ("Nylon 6", "PA6"),
    ]
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for run in p.runs:
                        if "Nylon 6" not in run.text:
                            continue
                        for old, new in NYLON_FIXES:
                            if old in run.text:
                                run.text = run.text.replace(old, new)
                                break
                        print(f"unified Nylon 6 -> PA6: {run.text[:70]}")

    # ---- 3. insert citing sentence + caption + table + note at end of Sect. 2.1
    anchor = None
    for p in doc.paragraphs:
        if p.text.strip().startswith("The three response variables are relative changes"):
            anchor = p
            break
    if anchor is None:
        raise SystemExit("Sect. 2.1 anchor paragraph not found")

    cite = clone_para_after(anchor, CITE_SENTENCE)

    caption_src = next(p for p in doc.paragraphs
                       if p.text.strip().startswith("Table 2 Dataset variables"))
    cap = deepcopy(caption_src._p)
    cite._p.addnext(cap)
    from docx.text.paragraph import Paragraph
    cap_para = Paragraph(cap, caption_src._parent)
    for extra in cap_para.runs[1:]:
        extra._element.getparent().remove(extra._element)
    cap_para.runs[0].text = CAPTION

    template = find_template_table(doc)
    new_tbl = build_table(doc, template)
    cap.addnext(new_tbl._tbl)

    note_src = next(p for p in doc.paragraphs
                    if p.text.strip().startswith("Note. The regime boundaries"))
    note = deepcopy(note_src._p)
    new_tbl._tbl.addnext(note)
    note_para = Paragraph(note, note_src._parent)
    for extra in note_para.runs[2:]:
        extra._element.getparent().remove(extra._element)
    note_para.runs[0].text = NOTE_LEAD
    if len(note_para.runs) > 1:
        note_para.runs[1].text = NOTE_BODY
    else:
        note_para.add_run(NOTE_BODY)

    doc.save(DOC)
    print(f"saved {DOC}")


if __name__ == "__main__":
    main()
