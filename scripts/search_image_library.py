#!/usr/bin/env python3
"""Search Dahbak's reusable image library by Arabic or English keywords."""
import argparse, json, pathlib, re, unicodedata
ROOT = pathlib.Path(__file__).resolve().parents[1]
INDEX = ROOT / "assets" / "image-library" / "index.json"
SYNONYMS = {
 "سبيكة": ["سبيكة ذهب","سبائك ذهب","gold bar","gold bullion"],
 "سبائك": ["سبائك ذهب","gold bar","gold bullion"],
 "جنيه": ["جنيهات ذهب","عملات ذهبية","gold coin","gold coins"],
 "جنيهات": ["جنيهات ذهب","عملات ذهبية","gold coins"],
 "ميزان": ["ميزان ذهب","وزن الذهب","gold scale","weighing scale"],
 "صياغة": ["ورشة ذهب","أدوات صياغة","goldsmith tools","jewelry workshop"],
 "مشغولات": ["مشغولات ذهبية","ذهب","gold jewelry"],
 "ذهب": ["gold","gold bar","gold bullion","gold coins","gold jewelry"],
}
def norm(value):
 value = unicodedata.normalize("NFKD", str(value).casefold())
 value = "".join(c for c in value if not unicodedata.combining(c))
 value = re.sub(r"[أإآٱ]", "ا", value)
 value = re.sub(r"[ـًٌٍَُِّْ]", "", value)
 return re.sub(r"[^\\w]+", " ", value).strip()
def terms(query):
 out = {norm(x) for x in re.split(r"[,،؛;|]+|\\s+", query) if norm(x)}
 for word in list(out):
  for syn in SYNONYMS.get(word, []): out.add(norm(syn))
 return {x for x in out if x}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("query", help="Arabic or English image description")
 ap.add_argument("--include-candidates", action="store_true", help="Include unapproved candidates for review")
 ap.add_argument("--limit", type=int, default=10)
 args=ap.parse_args()
 data=json.loads(INDEX.read_text(encoding="utf-8"))
 wanted=terms(args.query); results=[]
 for item in data.get("assets", []):
  if item.get("status") != "approved" and not (args.include_candidates and item.get("status")=="candidate"): continue
  fields=[item.get("category",""),item.get("description","")]+item.get("tags",[])
  hay=norm(" ".join(map(str,fields)))
  matched=[t for t in wanted if t and t in hay]
  if matched:
   score=len(matched)*10 + sum(2 for t in matched if t in map(norm,item.get("tags",[])))
   results.append((score,item))
 results.sort(key=lambda x:(-x[0],x[1].get("id","")))
 print(json.dumps({"query":args.query,"matches":[{"score":s,**a} for s,a in results[:max(1,args.limit)]],"note":"Only approved assets are returned by default. Candidates require visual review and are never auto-approved."},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
