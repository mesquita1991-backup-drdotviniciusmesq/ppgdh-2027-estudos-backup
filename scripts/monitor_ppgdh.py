import hashlib, json, re, urllib.request, datetime, pathlib, unicodedata
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
PATH=pathlib.Path("monitor-status.json")
URLS=["https://sigaa.ufpb.br/publico/processo-seletivo/editais/49486797","https://sigaa.ufpb.br/sigaa/public/programa/noticiasGerais.jsf?id=1931&lc=pt_BR"]
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.parts=[]; self.a=None; self.skip=0
    def handle_starttag(self, tag, attrs):
        if tag in ("script","style"): self.skip+=1
        if tag=="a": self.a=[dict(attrs).get("href",""),[]]
    def handle_endtag(self, tag):
        if tag in ("script","style") and self.skip: self.skip-=1
        if tag=="a" and self.a:
            self.links.append((self.a[0]," ".join(self.a[1]))); self.a=None
    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)
            if self.a: self.a[1].append(data)
def norm(s):
    return re.sub(r"\s+"," ",unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode()).lower().strip()
try: old=json.loads(PATH.read_text())
except Exception: old={}
previous={p["url"]:p for p in old.get("sources",[])}
sources=[]
for url in URLS:
    p={"url":url,"status":"erro","changed":False,"digest":previous.get(url,{}).get("digest"),"titles":previous.get(url,{}).get("titles",[])}
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"Horizonte-PPGDH-monitor/1.0 (consulta publica)"})
        with urllib.request.urlopen(req,timeout=25) as r:
            data=r.read(3000000); encoding=r.headers.get_content_charset() or "utf-8"
        parser=Parser(); parser.feed(data.decode(encoding,errors="replace"))
        visible=norm(" ".join(parser.parts))
        if len(visible)<400 or not any(s in visible for s in ("ppgdh","direitos humanos","direitos human")) or any(s in visible for s in ("access denied","captcha","checking your browser")):
            raise ValueError("Conteudo nao verificavel; possivel pagina dinamica ou bloqueio")
        titles=[]
        for href,title in parser.links:
            t=" ".join(title.split()); n=norm(t)
            if len(t)>10 and re.search(r"edital|retifica|resultado|homolog|isenc|selecao|reconsider|cronograma|matricula|convoca",n) and re.search(r"2027|10/2026|10/ppgdh|10/ppgdh/2026|mestrado",n):
                dest=urljoin(url,href)
                if urlparse(dest).hostname in ("sigaa.ufpb.br","sig-arq.ufpb.br"):
                    titles.append({"title":t[:240],"url":dest})
        # Only title/link fingerprints. No public replication of candidate lists.
        if not titles: raise ValueError("Nenhum titulo especifico verificavel; revisar fonte manualmente")
        titles=sorted({(t["title"],t["url"]) for t in titles})
        digest=hashlib.sha256(json.dumps(titles,ensure_ascii=False).encode()).hexdigest()
        prev=previous.get(url,{}).get("digest")
        p.update(status="verificado",changed=bool(prev and prev!=digest),digest=digest,titles=[{"title":t,"url":u} for t,u in titles],baseline=not bool(prev))
    except Exception as e: p["error"]=str(e)[:250]
    sources.append(p)
ok=sum(p["status"]=="verificado" for p in sources)
result={"checked_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"status":"verificado" if ok==len(sources) else "parcial" if ok else "falha","message":"Alteracoes em titulos/links especificos exigem conferencia oficial; anexos com mesmo link nao sao monitorados. Ausencia de coleta nao confirma ausencia de novidades.","sources":sources}
PATH.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(result["status"])
