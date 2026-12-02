import re, json, sqlite3, pathlib, sys, difflib
from typing import List, Dict, Any
#!/usr/bin/env python3
"""Persian document extraction pipeline. Reads corpus, extracts entities, writes JSON, builds SQLite."""

import re,json,sqlite3,pathlib,sys
from typing import List,Dict,Any
sys.path.insert(0, pathlib.Path(__file__).parent / "src")
from src.document_loader import load_txt, load_docx, load_html, load_pdf
sys.path.insert(0,pathlib.Path(__file__).parent/"src")
from src.document_loader import load_txt,load_docx,load_html,load_pdf

_P=r"[\u0600-\u06FF\u0750-\u077F]"
_O=("شركة","مؤسسة","سازمان")
_Pe=("فرد","شخص","اسم")
_D=re.compile(r"\b\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4}\b")
_AK=("تومان","ریال","USD","EUR")
_AP=re.compile(r"\b\d[\d,.]*\s*(?:"+"|".join(_AK)+r")\b")

def _load(p:pathlib.Path):
 s=p.suffix.lower()
 if s==".txt":return load_txt(p)
 if s==".docx":return load_docx(p)
 if s in (".html",".xls"):return load_html(p)
 if s==".pdf":return load_pdf(p)
 return []

def _tokens(t:str):
 return re.findall(_P+"+",t)

def _extract(txt:str,doc:str,loc:str):
 ents: List[Dict[str,Any]]= []
 for tok in _tokens(txt):
  idx=txt.find(tok)
  if idx==-1:continue
  ctx=txt[max(0,idx-15):idx+len(tok)+15].lower()
  if any(kw.lower() in ctx for kw in _O):
   ents.append({"entity_type":"organisation","original_text":tok,
                "source_document":doc,"source_location":loc})
  elif any(kw.lower() in ctx for kw in _Pe):
   ents.append({"entity_type":"person","original_text":tok,
                "source_document":doc,"source_location":loc})
 for m in _D.finditer(txt):
  ents.append({"entity_type":"date","original_text":m.group(),
               "source_document":doc,"source_location":loc})
 for m in _AP.finditer(txt):
  ents.append({"entity_type":"amount","original_text":m.group(),
               "source_document":doc,"source_location":loc})
 return ents

def _norm(s:str)->str:
 return re.sub(r"\s+"," ",s.strip().lower())

def _process(corpus:pathlib.Path):
 out=pathlib.Path("output"); out.mkdir(exist_ok=True)
 outmap:Dict[str,List[Dict]]={}
 for fp in sorted(corpus.iterdir()):
  if not fp.is_file():continue
  stem=fp.stem
  recs=_load(fp)
  all_ents:List[Dict]=[]
  for r in recs:
   txt=r.get("source_text",""); loc=r.get("source_location","")
   all_ents.extend(_extract(txt,stem,loc))
  with open(out/(stem+".json"),"w",encoding="utf-8") as f:
   json.dump(all_ents,f,ensure_ascii=False,indent=4)
  outmap[stem]=all_ents
  print(fp.name,len(all_ents))
 return outmap

def _conn(db:pathlib.Path)->sqlite3.Connection:
 c=sqlite3.connect(db); c.execute("PRAGMA journal_mode=WAL")
 c.execute("PRAGMA foreign_keys=ON")
 c.execute("CREATE TABLE IF NOT EXISTS organisations(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, normalized_name TEXT UNIQUE NOT NULL, source_file TEXT NOT NULL, source_location TEXT NOT NULL, national_identifier TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS people(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, normalized_name TEXT UNIQUE NOT NULL, source_file TEXT NOT NULL, source_location TEXT NOT NULL, national_identifier TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS relationships(id INTEGER PRIMARY KEY AUTOINCREMENT, person_name TEXT NOT NULL, role TEXT, organisation_name TEXT NOT NULL, date TEXT, source_file TEXT NOT NULL, source_location TEXT NOT NULL, FOREIGN KEY(person_name) REFERENCES people(normalized_name), FOREIGN KEY(organisation_name) REFERENCES organisations(normalized_name))")
 c.commit(); return c

def _insert(c:sqlite3.Connection,stem:str,ents:List[Dict]):
 for e in ents:
  t=e["original_text"]; l=e["source_location"]
  if e["entity_type"]=="organisation":
   c.execute("INSERT OR IGNORE INTO organisations (name,normalized_name,source_file,source_location,national_identifier) VALUES (?,?,?,?,?)",(t,_norm(t),stem,l,None))
  elif e["entity_type"]=="person":
   c.execute("INSERT OR IGNORE INTO people (name,normalized_name,source_file,source_location,national_identifier) VALUES (?,?,?,?,?)",(t,_norm(t),stem,l,None))
  elif e["entity_type"]=="relationship":
   c.execute("INSERT OR IGNORE INTO relationships (person_name,role,organisation_name,date,source_file,source_location) VALUES (?,?,?,?,?,?)",(e.get("person_name"),e.get("role"),e.get("organisation_name"),e.get("date"),stem,l))
 c.commit()

def _derive(c:sqlite3.Connection,by_doc:Dict[str,List[Dict]]):
 pers:Dict[str,set]={}; orgs:Dict[str,set]={}
 for doc,ents in by_doc.items():
  pers[doc]={_norm(e["original_text"]) for e in ents if e["entity_type"]=="person"}
  orgs[doc]={_norm(e["original_text"]) for e in ents if e["entity_type"]=="organisation"}
 for doc,pset in pers.items():
  for pn in pset:
   pops=next(e["original_text"] for e in by_doc[doc] if _norm(e["original_text"])==pn and e["entity_type"]=="person")
   for on in orgs[doc]:
    oops=next(e["original_text"] for e in by_doc[doc] if _norm(e["original_text"])==on and e["entity_type"]=="organisation")
    c.execute("""INSERT OR IGNORE INTO relationships (person_name,role,organisation_name,date,source_file,source_location) VALUES (?,NULL,?,?,?,?)""",(pops,oops,None,doc,None))
 c.commit()

def main():
 base=pathlib.Path(__file__).parent
 cnx=_conn(base/"pipeline.db")
 by_doc=_process(base/"corpus")
 for stem,ents in by_doc.items(): _insert(cnx,stem,ents)
 _derive(cnx,by_doc)
 cnx.close()
 print("Done – database at",base/"pipeline.db")

if __name__=="__main__": main()