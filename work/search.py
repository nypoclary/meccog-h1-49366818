import requests, json, time
E="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
qs=['APOE4 endosomal pH','ApoE4 astrocyte endosome acidification NHE6','APOE4 endolysosomal pH iPSC',
    'ApoE4 vacuolar ATPase endosome','APOE4 endosome acidification','APOE4 lysosomal pH astrocytes',
    'apolipoprotein E4 endosomal pH','APOE4 NHE6 endosome','APOE4 endolysosomal acidification microglia']
ids={}
for q in qs:
    r=requests.get(E+"esearch.fcgi",params=dict(db="pubmed",term=q,retmax=40,retmode="json")).json()
    l=r["esearchresult"]["idlist"]; print(q,"->",r["esearchresult"]["count"],len(l))
    for i in l: ids.setdefault(i,[]).append(q)
    time.sleep(0.4)
# citations of starting paper
r=requests.get("https://www.ebi.ac.uk/europepmc/webservices/rest/MED/29946028/citations",params=dict(format="json",pageSize=200)).json()
cites=[c["id"] for c in r.get("citationList",{}).get("citation",[]) if c.get("source")=="MED"]
print("citing 29946028:",len(cites))
for i in cites: ids.setdefault(i,[]).append("cites:29946028")
ids.setdefault("29946028",[]).append("seed")
json.dump(ids,open("work/candidate_ids.json","w"))
allids=list(ids)
recs={}
for k in range(0,len(allids),150):
    r=requests.post(E+"esummary.fcgi",data=dict(db="pubmed",id=",".join(allids[k:k+150]),retmode="json")).json()
    for u in r["result"]["uids"]: recs[u]=r["result"][u]
    time.sleep(0.4)
with open("work/candidates.tsv","w",encoding="utf8") as f:
    for u,d in recs.items():
        f.write(f"{u}\t{d.get('pubdate','')[:4]}\t{d.get('source','')}\t{d.get('title','')}\t{';'.join(ids[u])}\n")
print(len(recs))
