"""Build H1_submission.xlsx and evidence.jsonl from the extracted findings below.
Every quote is checked verbatim against the fetched source text (work/ft/<pmid>.xml or the
PubMed abstract in work/meta.json) before anything is written. PMIDs/DOIs come from work/meta.json
(PubMed efetch), never typed by hand."""
import html, json, re, shutil, sys
from openpyxl import load_workbook

H1 = ("In some types of non-Alzheimer's, non-aged human brain cells, for example astrocytes, "
      "APOE4 causes reduced endosome pH compared with APOE3.")
meta = json.load(open("work/meta.json", encoding="utf8"))


def source_text(pmid):
    m = meta[pmid]
    if m["fulltext"]:
        x = open(f"work/ft/{pmid}.xml", encoding="utf8").read()
        return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))), "full text (PMC)"
    return re.sub(r"\s+", " ", m["abstract"]), "abstract only"


NA_FT = ("N/A", "full_text_unavailable")
NA_NF = ("N/A", "not_found_in_source")

# (pmid, [findings]); finding = dict(desc, quote, summary, rel, system, loc, es, p, n, cls, strength, section)
PAPERS = [
 ("29946028", [
  dict(desc="Endosomes are abnormally acidified (reduced endosomal pH) in ApoE4 astrocytes compared with ApoE3, which traps LRP1 intracellularly and lowers surface LRP1 and Abeta clearance. Supports the hypothesis directly.",
       quote="Here, we show that aberrant endosomal acidification in ApoE4 astrocytes traps the low-density lipoprotein receptor-related protein (LRP1) within intracellular compartments, leading to loss of surface expression and Aβ clearance.",
       summary="(APOE3 -> APOE4) -> (more acidic endosomes in astrocytes -> LRP1 trapped -> less Aβ clearance) [SUPPORTS]",
       rel="0.95", system="ApoE4 vs ApoE3 astrocytes; endosomal pH measurement. Species, cell source (primary / iPSC / immortalized) and pH assay are not stated in the abstract, so it is not confirmed that these are human cells; strength lowered to 3 moderate for that reason. NOTE: abstract only, full text not retrievable via Europe PMC / NCBI PMC (not in the PMC open-access subset).",
       loc="Abstract (full text not retrieved)", es=NA_FT, p=NA_FT, n=NA_FT, cls="1", strength="3 moderate", section="abstract"),
  dict(desc="The endosomal hyperacidification in ApoE4 astrocytes is attributed to APOE4-selective down-regulation of the Na+/H+ exchanger NHE6, the proton leak pathway of endosomes (mechanism for reduced endosomal pH).",
       quote="Pathological endosome acidification is caused by ε4 risk allele-selective down-regulation of the Na + /H + exchanger isoform NHE6, which functions as a critical leak pathway for endosomal protons.",
       summary="(APOE3 -> APOE4) -> (less NHE6 -> less endosomal proton leak -> lower endosomal pH) [SUPPORTS]",
       rel="0.8", system="ApoE4 vs ApoE3 astrocytes; NHE6 expression and endosomal pH. Cell source and assays not stated in the abstract. NOTE: abstract only.",
       loc="Abstract (full text not retrieved)", es=NA_FT, p=NA_FT, n=NA_FT, cls="3", strength="3 moderate", section="abstract"),
  dict(desc="HDAC inhibitors that restore NHE6 expression normalize the ApoE4-specific endosomal pH defect (and LRP1 trafficking and amyloid clearance), i.e. the pH defect is APOE4-specific and reversible.",
       quote="HDAC inhibitors that restored NHE6 expression normalized ApoE4-specific defects in endosomal pH, LRP1 trafficking, and amyloid clearance.",
       summary="(APOE4 + HDAC inhibitor -> NHE6 restored) -> (endosomal pH normalized) [SUPPORTS, pharmacological rescue]",
       rel="0.7", system="ApoE4 astrocytes treated with HDAC inhibitors; endosomal pH. Class 5 because this is a rescue experiment (drug restores NHE6) rather than a genotype comparison. NOTE: abstract only.",
       loc="Abstract (full text not retrieved)", es=NA_FT, p=NA_FT, n=NA_FT, cls="5", strength="3 moderate", section="abstract"),
 ]),
 ("40845853", [
  dict(desc="CONTRADICTING: in human iPSC-derived brain endothelial cells from two isogenic APOE3/APOE4 pairs, ApoE4 endosomes are LESS acidic (higher endosomal pH; lower pHrodo-Tf / Alexa647-Tf ratio) than ApoE3, the opposite direction to the hypothesis in this brain cell type.",
       quote="This result points to a higher uptake of Tf and to a higher endosomal pH (i.e., less acidic) in ApoE4 iCE-BECs.",
       summary="(APOE3 -> APOE4) -> (higher endosomal pH, less acidic endosomes, in brain endothelial cells) [CONTRADICTS the hypothesis]",
       rel="0.85", system="Human iPSC-derived brain endothelial-like cells (iCE-BECs), two isogenic pairs homozygous ApoE3 vs ApoE4 (Bioni037-A/-A4; Alstem iPS26/iPS16); live imaging of transferrin-pHrodo Red / transferrin-Alexa647 ratio per endosome after 10 min uptake; two-way ANOVA (genotype x iPSC line). Caveat: endothelial cells, not astrocytes; ratio is not calibrated to absolute pH.",
       loc="Fig 5E-F", es=("qualitative", "printed_in_text"), p=("<0.01", "printed_in_text"), n=("3", "printed_in_text"),
       cls="1", strength="2 strong", section="results; Figure 5 legend"),
 ]),
 ("32517777", [
  dict(desc="CONTRADICTING (small effect, different compartment): in immortalized astrocytes expressing human APOE, acidic (lysosome-related) organelles are slightly MORE ALKALINE in APOE4 than APOE3, by 0.14 pH units (significant); authors describe pH as essentially similar between genotypes.",
       quote="We found that both APOE3 and APOE4 astrocytes had standard lysosomal-related pH, with a minimal but significant difference of 0.14 pH units between genotypes, APOE4 lysosomes being more alkaline (Fig. 4 g).",
       summary="(APOE3 -> APOE4) -> (acidic organelles +0.14 pH units, slightly less acidic, in astrocytes) [CONTRADICTS on lysosome-related compartment]",
       rel="0.7", system="Immortalized astrocytes from human APOE3 vs APOE4 targeted-replacement mice (gift from D. Holtzman); ratiometric LysoSensor Yellow/Blue DND-160 fluorometry of acidic organelles; unpaired t-test. Caveat: mouse cells expressing human APOE, immortalized (aneuploid); measures lysosome-related acidic stores, not specifically endosomes. Effect = 0.14 pH units (not expressible as %/fold).",
       loc="Fig 4g", es=("qualitative", "printed_in_text"), p=("<0.05", "printed_in_text"), n=("3", "printed_in_text"),
       cls="3", strength="3 moderate", section="results; Figure 4 legend"),
  dict(desc="APOE4 immortalized astrocytes express more of the proton pump V-ATPase subunit V0D1 than APOE3, yet acidic-organelle pH is not lower; the acidification machinery is up-regulated without a more acidic lumen.",
       quote="Indeed, the expression of V-ATPase subunit V 0 D 1 , which is highly expressed in astrocytes [ 61 ], was higher in APOE4 cells than in APOE3 cells (Fig. 4 f).",
       summary="(APOE3 -> APOE4) -> (more V-ATPase V0D1, but no lower organelle pH) [MIXED / indirect]",
       rel="0.4", system="Immortalized APOE3 vs APOE4 targeted-replacement mouse astrocytes; Western blot of V-ATPase V0D1 normalized to beta-actin. Caveat: protein abundance of a pump subunit is only a surrogate for compartment pH; exact P value not printed (stars only).",
       loc="Fig 4f", es=("qualitative", "printed_in_text"), p=NA_NF, n=("4", "printed_in_text"),
       cls="3", strength="5 very weak", section="results; Figure 4 legend"),
 ]),
 ("41103078", [
  dict(desc="CONTRADICTING (lysosomes, neuronal line): Neuro-2a cells expressing human APOE4 have strongly alkalinized lysosomes (pH 5.86) compared with human APOE3 (pH 4.30), measured ratiometrically with Oregon Green dextran. The paper also cites (not measured here) an astrocyte lysosomal pH of 5.20 (APOE4) vs 4.08 (APOE3) from Prasad & Rao 2018.",
       quote="We found that HsAPOE4-expressing cells exhibit dramatic lysosomal alkalinization (pH = 5.86) compared to HsAPOE3 (pH = 4.30) cells ( Figure 1C–E ), reminiscent of previous results in APOE4-expressing astrocyte lysosomes (pH = 5.20, compared to pH = 4.08 in APOE3 astrocytes) [ 26 ].",
       summary="(APOE3 -> APOE4) -> (lysosomal pH 4.30 -> 5.86, less acidic lysosomes in neuronal cells) [CONTRADICTS on lysosomal compartment]",
       rel="0.6", system="Mouse Neuro-2a neuroblastoma cell line stably expressing human APOE3 vs APOE4 (and parental APOE-/-); Oregon Green 70 kDa dextran pulse-chase ratiometric lysosomal pH with standard curve; 2-way ANOVA + Bonferroni. Caveat: mouse tumour cell line, lysosomes rather than endosomes; exact P not printed and legend star key is garbled.",
       loc="Fig 1C-E", es=("qualitative", "printed_in_text"), p=("N/A", "ambiguous_panel"), n=("3", "printed_in_text"),
       cls="3", strength="3 moderate", section="results; Figure 1 legend"),
  dict(desc="LysoTracker staining of acidic compartments is significantly reduced in human APOE4- vs APOE3-expressing Neuro-2a cells (fewer and/or less acidic endolysosomes).",
       quote="We found that the LysoTracker intensity was significantly reduced in HsAPOE4-expressing cells ( Figure 1A,B ), suggesting either endolysosomal alkalinization or a reduction in endolysosomal density.",
       summary="(APOE3 -> APOE4) -> (less LysoTracker signal: endolysosomal alkalinization or fewer compartments) [CONTRADICTS, surrogate readout]",
       rel="0.45", system="Neuro-2a cells expressing human APOE3 vs APOE4; LysoTracker Deep Red imaging (bafilomycin A1 control). Caveat: LysoTracker conflates compartment number and acidity.",
       loc="Fig 1A-B", es=("qualitative", "printed_in_text"), p=("<0.05", "printed_in_text"), n=("3", "printed_in_text"),
       cls="3", strength="4 weak", section="results; Figure 1 legend"),
 ]),
 ("40675218", [
  dict(desc="CONTRADICTING (lysosomes, neurons, long culture): in primary neurons from human APOE targeted-replacement mice at 25 DIV, total LysoTracker intensity per neuronal cell body is 35.6% lower and LysoTracker-positive vesicle number 19.8% lower in ApoE4 than ApoE3, i.e. fewer/less acidic degradative compartments in ApoE4.",
       quote="Remarkedly, similar to the DQ BSA results, we detected a 19.8% lower number of LysoTracker positive vesicles ( p = 0.011) and a 35.6% lower total LysoTracker intensity per neuronal cell body ( p = 0.0059) in ApoE4 compared to ApoE3 neurons ( Fig. 4 , I – K ), supporting the scenario that ApoE4 neurons, after longer time in culture, have lower number of active degradative compartments.",
       summary="(APOE3 -> APOE4) -> (35.6% less LysoTracker intensity in neurons: fewer/less acidic lysosomes) [CONTRADICTS, surrogate readout]",
       rel="0.45", system="Primary mixed hippocampal/cortical cultures from human ApoE3 vs ApoE4 targeted-replacement (and ApoE KO) mouse embryos, neurons imaged live at 25-26 DIV with LysoTracker Red DND-99 (Operetta high-content imaging); Kruskal-Wallis + Dunn's for total intensity (Fig 4J), one-way ANOVA + Tukey's for vesicle number (Fig 4K). Caveat: mouse neurons; LysoTracker reports number and acidity together; effect emerged only with prolonged time in culture.",
       loc="Fig 4I-K", es=("35.6%", "printed_in_text"), p=("0.0059", "printed_in_text"), n=("6", "printed_in_text"),
       cls="3", strength="4 weak", section="results; Figure 4 legend"),
 ]),
]

# ---- verify quotes ----
bad = 0
for pmid, fs in PAPERS:
    txt, _ = source_text(pmid)
    for f in fs:
        if f["quote"] not in txt:
            print("QUOTE NOT FOUND", pmid, f["quote"][:80]); bad += 1
if bad:
    sys.exit("abort: unverified quotes")

shutil.copy("submission_template.xlsx", "H1_submission.xlsx")
wb = load_workbook("H1_submission.xlsx")
ws = wb["Submission"]
ws["A2"] = H1
ev = open("evidence.jsonl", "w", encoding="utf8")
r = 3
for i, (pmid, fs) in enumerate(PAPERS, 1):
    m = meta[pmid]
    pid = f"P{i}"
    for col, val in zip("BCDE", [m["doi"], "PubMed published", str(pmid), pid]):
        ws[f"{col}{r}"] = val
    r += 1
    for j, f in enumerate(fs, 1):
        fid = f"{pid}.F{j}"
        vals = [fid, f["desc"], f["quote"], f["summary"], f["rel"], f["system"], f["loc"],
                f["es"][0], f["es"][1], f["p"][0], f["p"][1], f["n"][0], f["n"][1], f["cls"], f["strength"]]
        for col, val in zip("EFGHIJKLMNOPQRS", vals):
            ws[f"{col}{r}"] = val
        _, src = source_text(pmid)
        ev.write(json.dumps(dict(paper_id=pid, finding_id=fid, pmid=pmid, quote=f["quote"],
                                 section=f["section"], source=src), ensure_ascii=False) + "\n")
        r += 1
ev.close()

ms = wb["Method"]
fill = {"Team": "49366818", "Team leader": "Claryquinn", "Team leader email": "<see submission sheet>",
        "Method URL": "TO FILL", "Commit SHA": "TO FILL", "Who did the work": "both",
        "Model and version": "claude-opus-5-5 (Claude Code desktop app)"}
for row in range(1, 8):
    ms[f"B{row}"] = fill[ms[f"A{row}"].value]
wb.save("H1_submission.xlsx")
print("wrote H1_submission.xlsx rows 3 ..", r - 1, "and evidence.jsonl")
