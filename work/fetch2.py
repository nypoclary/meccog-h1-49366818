import requests, re, json, sys, time, html, os
E="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
EP="https://www.ebi.ac.uk/europepmc/webservices/rest/"
def get(url,**kw):
    for a in range(2):
        try:
            r=requests.get(url,timeout=30,**kw)
            if r.ok: return r
        except Exception as e: print("  retry",a,type(e).__name__,flush=True)
        time.sleep(2)
    return None
meta=json.load(open("work/meta.json")) if os.path.exists("work/meta.json") else {}
for p in sys.argv[1:]:
    # PubMed metadata (authoritative)
    x=get(E+"efetch.fcgi",params=dict(db="pubmed",id=p,retmode="xml")).text
    doi=re.search(r'<ArticleId IdType="doi">([^<]+)</ArticleId>',x); pmc=re.search(r'<ArticleId IdType="pmc">([^<]+)</ArticleId>',x)
    title=re.sub(r"<[^>]+>","",re.search(r"<ArticleTitle>(.*?)</ArticleTitle>",x,re.S).group(1))
    abst=html.unescape(re.sub(r"<[^>]+>"," ",(" ".join(re.findall(r"<AbstractText[^>]*>(.*?)</AbstractText>",x,re.S)))))
    au=re.search(r"<LastName>([^<]+)</LastName>",x); yr=re.search(r"<PubDate>\s*<Year>(\d{4})",x)
    jn=re.search(r"<ISOAbbreviation>([^<]+)</ISOAbbreviation>",x)
    m=dict(pmid=p,doi=doi.group(1) if doi else None,pmcid=pmc.group(1) if pmc else None,title=title,abstract=abst,
           first_author=au.group(1) if au else None,year=yr.group(1) if yr else None,journal=jn.group(1) if jn else None,fulltext=None)
    txt=""
    if m["pmcid"]:
        r=get(E+"efetch.fcgi",params=dict(db="pmc",id=m["pmcid"].replace("PMC",""),retmode="xml"))
        if r is not None and "<body" in r.text: txt=r.text; m["fulltext"]="ncbi_pmc"
        else:
            try:
                r=requests.get(EP+f"{m['pmcid']}/fullTextXML",timeout=15)
                if r.ok and len(r.text)>5000: txt=r.text; m["fulltext"]="europepmc"
            except Exception as e: print("  epmc fail",type(e).__name__,flush=True)
    if txt: open(f"work/ft/{p}.xml","w",encoding="utf8").write(txt)
    meta[p]=m
    json.dump(meta,open("work/meta.json","w"),indent=1)
    plain=html.unescape(re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",txt or abst)))
    sents=re.split(r"(?<=[.;])\s+(?=[A-Z(])",plain)
    hits=[s for s in sents if re.search(r"\bpH\b|acidif|alkalin",s) and re.search(r"E4|ApoE4|APOE4|apoE4|ε4|E3",s)]
    print(f"\n#### {p} {m['first_author']} {m['year']} pmc={m['pmcid']} ft={m['fulltext']} | {title}",flush=True)
    for s in hits[:14]: print("  -",s[:420],flush=True)
    time.sleep(0.4)
