"""Verificação agendada das fontes oficiais do Edital 10/PPGDH/2026.
Fontes: API pública do SIGAA, PDF do edital, avisos do processo e notícias PPGDH.
Somente grava monitor-status.json; não coleta dados pessoais.
"""
import datetime
import hashlib
import json
import os
import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

STATUS = Path(os.environ.get("HORIZONTE_MONITOR_STATUS", "monitor-status.json"))
API = "https://api.ufpb.br/sigaa/processo-seletivo/publico/editais/49486797"
NEWS = "https://sigaa.ufpb.br/sigaa/public/programa/noticiasGerais.jsf?id=1931&lc=pt_BR"
ALLOWED = {"api.ufpb.br", "sigaa.ufpb.br", "sig-arq.ufpb.br"}
LIMIT = 12_000_000

def permitted(url):
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or u.hostname not in ALLOWED:
        raise ValueError("URL fora das fontes oficiais")
    return url

def read(url, kind):
    permitted(url)
    req = urllib.request.Request(url, headers={"User-Agent":"Horizonte-PPGDH-monitor/2.1",
                                                "Accept":"application/json,application/pdf,text/html,*/*"})
    with urllib.request.urlopen(req, timeout=25) as r:
        permitted(r.geturl())
        b = r.read(LIMIT + 1)
        if len(b) > LIMIT: raise ValueError("Resposta excessiva")
    if kind == "pdf" and (len(b) < 1000 or not b.startswith(b"%PDF")):
        raise ValueError("Resposta não é um PDF verificável")
    if kind == "json": return b, json.loads(b.decode("utf-8-sig"))
    if kind == "html": return b, b.decode("utf-8", "replace")
    return b, None

def digest(x):
    return hashlib.sha256(x).hexdigest()

def jsonhash(x):
    return digest(json.dumps(x, sort_keys=True, ensure_ascii=False,
              separators=(",",":")).encode("utf-8"))

class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.link = [], None
    def handle_starttag(self, tag, attrs):
        if tag == "a": self.link = [dict(attrs).get("href", ""), []]
    def handle_data(self, data):
        if self.link: self.link[1].append(data)
    def handle_endtag(self, tag):
        if tag == "a" and self.link:
            self.links.append((self.link[0], " ".join(self.link[1])))
            self.link = None

def relevant_links(html):
    p = Anchors()
    p.feed(html)
    result = {}
    for raw, title in p.links:
        title = " ".join(title.split())
        if not re.search(r"(PROCESSO SELETIVO 2027|SELE[ÇC][AÃ]O.{0,35}2027|RETIFICA[ÇC][AÃ]O.{0,35}2027|RESULTADO.{0,35}2027)", title, re.I):
            continue
        # SIGAA emits unescaped &noticia in some href attributes; HTMLParser
        # decodes the leading &not entity. Restore the official query key.
        raw = raw.replace("\u00acicia=", "&noticia=")
        url = urllib.parse.urljoin(NEWS, raw)
        try: permitted(url)
        except ValueError: continue
        if "noticias_desc.jsf" in url:
            result[url] = title
    return [{"url":url,"title":title} for url,title in sorted(result.items())]

def pdf_urls(obj):
    out=set()
    def walk(v):
        if isinstance(v,dict):
            for e in v.values(): walk(e)
        elif isinstance(v,list):
            for e in v: walk(e)
        elif isinstance(v,str) and v.startswith("https://") and ".pdf" in v.lower():
            try:out.add(permitted(v))
            except ValueError:pass
    walk(obj)
    return sorted(out)

def run():
    try: old=json.loads(STATUS.read_text("utf-8"))
    except (OSError,ValueError): old={}
    oldsources={x.get("id"):x for x in old.get("sources",[]) if x.get("id")}
    oldfiles={x.get("url"):x for x in old.get("attachments",[]) if x.get("url")}
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    sources,attachments,alerts=[],[],[]
    def verify(name,url,kind="json"):
        item={"id":name,"url":url,"status":"erro","changed":False,
              "digest":oldsources.get(name,{}).get("digest"),"required":True}
        try:
            raw,parsed=read(url,kind)
            if kind == "html":
                # Programme news fingerprint is calculated from relevant 2027
                # titles and links below, never from volatile page markup.
                item.update(status="verificado",bytes=len(raw))
                return parsed
            new=jsonhash(parsed)
            oldhash=item.get("digest")
            item.update(status="verificado",digest=new,changed=bool(oldhash and oldhash!=new),
                        bytes=len(raw),baseline=not bool(oldhash))
            if item["changed"]:
                alerts.append({"source":name,"url":url,"type":"conteudo_alterado"})
            return parsed
        except Exception as ex:
            item["error"]=str(ex)[:240]
            return None
        finally:
            sources.append(item)

    edital=verify("edital_api",API)
    avisos=verify("avisos_edital_api",API+"/noticias")
    ofertas=verify("ofertas_api",API+"/ofertas")
    noticias=verify("noticias_programa",NEWS,"html")
    publicnews=[]
    if isinstance(noticias,str):
        publicnews=relevant_links(noticias)
        if not publicnews:
            src=sources[-1];src.update(status="erro",error="Seleção 2027 não localizada nas notícias públicas")
        else:
            # Fingerprint the relevant titles/URLs rather than unrelated program posts.
            src=sources[-1];new=jsonhash(publicnews);prior=oldsources.get("noticias_programa",{}).get("digest")
            src.update(digest=new,changed=bool(prior and new!=prior),count=len(publicnews))
            if src["changed"] and not any(x["source"]=="noticias_programa" for x in alerts):
                alerts.append({"source":"noticias_programa","url":NEWS,"type":"titulos_ou_links_alterados"})
    if isinstance(edital,dict):
        if edital.get("id") != 49486797 or edital.get("numero_edital")!=10 or edital.get("ano_ingresso")!=2027:
            sources.append({"id":"identidade_edital","url":API,"status":"erro","required":True,
                            "error":"Identificação do edital diverge do esperado"})
        filedata=edital.get("arquivo_edital") or {}
        targets=[(filedata.get("link"),"edital_pdf",filedata)]
        targets += [(u,"anexo_aviso_pdf",{}) for u in pdf_urls(avisos)[:20]] if isinstance(avisos,list) else []
        for url,typ,metadata in targets:
            item={"url":url or API,"type":typ,"status":"erro","changed":False,
                  "sha256":oldfiles.get(url,{}).get("sha256")}
            try:
                if not url: raise ValueError("Link oficial do PDF ausente")
                raw,_=read(url,"pdf")
                if metadata.get("length") and len(raw)!=int(metadata["length"]):
                    raise ValueError("Tamanho do PDF diverge da API do SIGAA")
                new=digest(raw);previous=item.get("sha256")
                item.update(status="verificado",sha256=new,bytes=len(raw),
                            changed=bool(previous and previous!=new),
                            catalog_hash=metadata.get("hash")) # Catalog hash is opaque, NOT assumed MD5.
                if item["changed"]:
                    alerts.append({"source":typ,"url":url,"type":"pdf_alterado"})
            except Exception as ex:
                item["error"]=str(ex)[:240]
            attachments.append(item)
    else:
        attachments.append({"url":API,"type":"edital_pdf","status":"erro",
                            "error":"API indisponível: não foi possível resolver PDF oficial"})
    ok=all(x["status"]=="verificado" for x in sources) and bool(attachments) and all(x["status"]=="verificado" for x in attachments)
    state="verificado" if ok else ("parcial" if any(x["status"]=="verificado" for x in sources) else "falha")
    result={"schema":"horizonte-monitor-v2","checked_at":now,
            "last_successful":now if ok else old.get("last_successful"),
            "status":state,
            "message":("Edital 10/2026 validado diretamente na API oficial, seu PDF por SHA-256, avisos, ofertas e notícias."
                       if ok else "Cobertura incompleta: confira fontes oficiais e os erros abaixo."),
            "sources":sources,"attachments":attachments,
            "notices":avisos if isinstance(avisos,list) else [],
            "program_news":publicnews,"alerts":alerts,
            "selection_page":"https://sigaa.ufpb.br/publico/processo-seletivo/editais/49486797",
            "method":"API oficial usada pelo portal público SIGAA; fingerprint canônico JSON; SHA-256 de PDF e notícias."
            }
    STATUS.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":state,"sources":{x["id"]:x["status"] for x in sources},
                      "attachments":{x["type"]:x["status"] for x in attachments},
                      "news_count":len(publicnews),"alerts":len(alerts)},ensure_ascii=False))
    if not ok:raise SystemExit("Monitoração parcial — verificar monitor-status.json")

if __name__=="__main__":run()
