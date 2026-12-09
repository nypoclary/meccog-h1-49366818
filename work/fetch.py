import requests, re, json, sys, time, html
ids=sys.argv[1:]
EP="https://www.ebi.ac.uk/europepmc/webservices/rest/"
meta={}
for p in ids:
    r=requests.get(EP+"search",params=dict(query=f"EXT_ID:{p} AND SRC:MED",resultType="core",format="json"),timeout=25).json()
    res=r["resultList"]["result"]
    if not res: print(p,"NOT FOUND"); continue
    d=res[0]; pmcid=d.get("pmcid"); oa=d.get("isOpenAccess")
    meta[p]=dict(pmcid=pmcid,oa=oa,doi=d.get("doi"),title=d.get("title"),abstract=d.get("abstractText",""))
    txt=""
    if pmcid:
        x=requests.get(EP+f"{pmcid}/fullTextXML",timeout=40)
        if x.ok and len(x.text)>5000:
            open(f"work/ft/{p}.xml","w",encoding="utf8").write(x.text); txt=x.text
    meta[p]["fulltext"]=bool(txt)
    plain=re.sub(r"<[^>]+>"," ",txt) if txt else re.sub(r"<[^>]+>"," ",meta[p]["abstract"])
    plain=html.unescape(re.sub(r"\s+"," ",plain))
    sents=re.split(r"(?<=[.;])\s+(?=[A-Z(])",plain)
    hits=[s for s in sents if re.search(r"\bpH\b|acidif|alkalin",s) and re.search(r"E4|ApoE4|APOE4|apoE4|E3|ε4",s)]
    print(f"\n#### {p} pmc={pmcid} oa={oa} ft={bool(txt)} | {d.get('title')}")
    for s in hits[:12]: print("  -",s[:400])
    time.sleep(0.3)
old=json.load(open("work/meta.json")) if __import__("os").path.exists("work/meta.json") else {}
old.update(meta); json.dump(old,open("work/meta.json","w"),indent=1)
