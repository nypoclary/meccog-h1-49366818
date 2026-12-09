"""Local pre-check for H1_submission.xlsx (the official validator runs on the website).
Usage: python validate.py [H1_submission.xlsx] [--no-network]
Prints PASS/FAIL per rule, following RULES.md."""
import json, re, sys, time
from openpyxl import load_workbook

SUB = next((a for a in sys.argv[1:] if a.endswith(".xlsx")), "H1_submission.xlsx")
NET = "--no-network" not in sys.argv
H1 = ("In some types of non-Alzheimer's, non-aged human brain cells, for example astrocytes, "
      "APOE4 causes reduced endosome pH compared with APOE3.")
SOURCE = {"PubMed published", "PubMed preprint", "Web article", "Database", "Other"}
PROV = {"printed_in_text", "visual_only", "estimated_from_figure", "supplement_only",
        "not_found_in_source", "full_text_unavailable", "ambiguous_panel"}
ABSENT = {"not_found_in_source", "full_text_unavailable", "ambiguous_panel"}
STRENGTH = {"1 very strong", "2 strong", "3 moderate", "4 weak", "5 very weak"}
PAPER_COLS = "BCDE"            # filled on paper rows; F..S left empty (RULES.md)
FINDING_COLS = "EFGHIJKLMNOPQRS"  # filled on finding rows; B..D left empty
results = []


def check(name, problems):
    results.append((name, not problems))
    print(f"[{'PASS' if not problems else 'FAIL'}] {name}")
    for p in problems[:15]:
        print("       -", p)


def s(v):
    return "" if v is None else str(v).strip()


wb = load_workbook(SUB)
tpl = load_workbook("submission_template.xlsx")
ws, tws = wb["Submission"], tpl["Submission"]

check("sheets identical to template", [] if wb.sheetnames == tpl.sheetnames
      else [f"{wb.sheetnames} != {tpl.sheetnames}"])
check("headers identical to template (A1:S1)",
      [f"{c.coordinate}: {c.value!r} != {t.value!r}" for c, t in zip(ws[1], tws[1]) if c.value != t.value]
      + ([f"max_column {ws.max_column} != 19"] if ws.max_column != 19 else []))
check("A2 == exact H1 statement", [] if ws["A2"].value == H1 else [repr(ws["A2"].value)])
check("row 2 has nothing outside A2", [c.coordinate for c in ws[2][1:] if s(c.value)])
dv = lambda w: sorted((str(d.sqref), d.formula1) for d in w.data_validations.dataValidation)
check("data validation preserved", [] if dv(ws) == dv(tws) else ["dropdowns differ from template"])

rows = [r for r in range(3, ws.max_row + 1) if any(s(c.value) for c in ws[r])]
blank, pmid_bad, doi_bad, ids_bad, cat_bad, stat_bad = [], [], [], [], [], []
papers, findings = [], []
exp_p, cur, exp_f = 1, None, 1
for r in rows:
    v = {c.column_letter: s(c.value) for c in ws[r]}
    if v["A"]:
        blank.append(f"row {r}: column A must be empty below row 2")
    rid = v["E"]
    if re.fullmatch(r"P\d+", rid):
        if int(rid[1:]) != exp_p:
            ids_bad.append(f"row {r}: {rid}, expected P{exp_p}")
        exp_p, cur, exp_f = int(rid[1:]) + 1, rid, 1
        blank += [f"row {r} col {c} empty" for c in PAPER_COLS if not v[c]]
        blank += [f"row {r} col {c} should be empty on a paper row" for c in "FGHIJKLMNOPQRS" if v[c]]
        if not re.fullmatch(r"\d+", v["D"]):
            pmid_bad.append(f"row {r}: {v['D']!r}")
        if not re.fullmatch(r"10\.\d{4,9}/\S+", v["B"]):
            doi_bad.append(f"row {r}: {v['B']!r}")
        if v["C"] not in SOURCE:
            cat_bad.append(f"row {r} C: {v['C']!r}")
        papers.append((rid, v["D"], v["B"]))
    elif re.fullmatch(r"P\d+\.F\d+", rid):
        p, f = rid.split(".")
        if p != cur or int(f[1:]) != exp_f:
            ids_bad.append(f"row {r}: {rid}, expected {cur}.F{exp_f}")
        exp_f = int(f[1:]) + 1
        blank += [f"row {r} col {c} empty" for c in FINDING_COLS if not v[c]]
        blank += [f"row {r} col {c} should be empty on a finding row" for c in "BCD" if v[c]]
        for c in "MOQ":
            if v[c] not in PROV:
                cat_bad.append(f"row {r} {c}: {v[c]!r}")
        if v["R"] not in {"1", "2", "3", "4", "5"}:
            cat_bad.append(f"row {r} R: {v['R']!r}")
        if v["S"] not in STRENGTH:
            cat_bad.append(f"row {r} S: {v['S']!r}")
        try:
            assert 0 <= float(v["I"]) <= 1
        except Exception:
            cat_bad.append(f"row {r} I relevance: {v['I']!r}")
        for val, prov, shape in ((v["L"], v["M"], r"~?\d+(\.\d+)?(%|x)|[a-zA-Z]+\s*=\s*-?\d+(\.\d+)?|qualitative"),
                                 (v["N"], v["O"], r"[<>]=?\s*\d+(\.\d+)?([eE][-+]?\d+)?|\d+(\.\d+)?([eE][-+]?\d+)?"),
                                 (v["P"], v["Q"], r"~?\d+(\s*-\s*\d+)?")):
            if val != "N/A" and not re.fullmatch(shape, val, re.I):
                stat_bad.append(f"row {r}: bad value {val!r}")
            if (val == "N/A") != (prov in ABSENT):
                stat_bad.append(f"row {r}: value {val!r} inconsistent with provenance {prov!r}")
        findings.append(rid)
    else:
        ids_bad.append(f"row {r}: ID {rid!r} is neither P# nor P#.F#")

check("no empty cells in used rows (applicable columns; see RULES.md)", blank)
check("PubMed IDs digits only", pmid_bad)
check("DOIs match ^10\\.\\d{4,9}/\\S+$", doi_bad)
check("Paper IDs sequential, finding IDs P#.F# sequential under their paper", ids_bad)
check("categorical columns use allowed values (C, M/O/Q, R, S, I in 0..1)", cat_bad)
check("statistic values match format and provenance", stat_bad)
check("every paper has at least one finding",
      [p for p, _, _ in papers if not any(f.startswith(p + ".") for f in findings)])

ev = [json.loads(l) for l in open("evidence.jsonl", encoding="utf8") if l.strip()]
evid = {e["finding_id"] for e in ev}
check("every finding row has an evidence.jsonl entry", [f for f in findings if f not in evid])
quote_bad = []
for r in rows:
    fid, q = s(ws[f"E{r}"].value), s(ws[f"G{r}"].value)
    if fid in evid and q != "N/A" and not any(q in e["quote"] for e in ev if e["finding_id"] == fid):
        quote_bad.append(f"{fid}: sheet quote not contained in evidence.jsonl quote")
check("Finding quote (col G) is contained in the saved evidence quote", quote_bad)

meta = ws_m = wb["Method"]
check("Method sheet: B1-B7 filled (no placeholders)",
      [f"B{i} ({s(ws_m[f'A{i}'].value)}) empty or placeholder" for i in range(1, 8)
       if not s(ws_m[f"B{i}"].value) or "TO FILL" in s(ws_m[f"B{i}"].value)])

if NET:
    import requests
    bad = []
    for pid, pmid, doi in papers:
        x = requests.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
                         params=dict(db="pubmed", id=pmid, retmode="json"), timeout=30).json()["result"][pmid]
        live_doi = next((a["value"] for a in x["articleids"] if a["idtype"] == "doi"), "")
        if live_doi.lower() != doi.lower():
            bad.append(f"{pid} PMID {pmid}: sheet DOI {doi} != PubMed DOI {live_doi}")
        else:
            print(f"       {pid} PMID {pmid} OK: {x['title'][:90]}")
        time.sleep(0.4)
    check("spot-check: PMIDs re-fetched from PubMed, DOI matches", bad)

n_fail = sum(not ok for _, ok in results)
print(f"\n{len(results) - n_fail}/{len(results)} checks passed")
sys.exit(1 if n_fail else 0)
