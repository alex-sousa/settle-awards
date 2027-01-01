"""Weekly film award catalog. Public Wikidata statements only (CC0)."""
import datetime as dt
import hashlib
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATS = json.loads((ROOT / "categories.json").read_text(encoding="utf8"))
UA = "SettleAwards/1.0 (https://github.com/alex-sousa/settle-awards/issues)"

def query(cat, year):
    award="wd:"+cat[2] if len(cat)>2 else "?award"
    lookup="" if len(cat)>2 else "<https://en.wikipedia.org/wiki/"+cat[1]+"> schema:about ?award ."
    def branch(prop,win):
        return "{ "+lookup+" ?s ps:"+prop+" "+award+" . ?recipient p:"+prop+" ?s . BIND("+str(win)+" AS ?win) }"
    return """
SELECT DISTINCT ?id ?year ?win ?title WHERE {
 hint:Query hint:optimizer "None" .
 { %s UNION %s }
 OPTIONAL { ?s pq:P585 ?date }
 OPTIONAL { ?s pq:P805 ?event . ?event wdt:P585 ?ceremony }
 BIND(YEAR(COALESCE(?ceremony,?date)) AS ?year)
 FILTER(?year >= %d && ?year <= %d)
 OPTIONAL { ?s pq:P1686 ?work }
 BIND(COALESCE(?work,?recipient) AS ?film)
 ?film wdt:P4947 ?id .
 SERVICE wikibase:label {
   bd:serviceParam wikibase:language "pt-br,pt,en" .
   ?film rdfs:label ?title .
 }
} LIMIT 1000""" % (branch("P166",1),branch("P1411",0),year-9,year)

def fetch(cat,year):
    url="https://query.wikidata.org/sparql?"+urllib.parse.urlencode(
        {"format":"json","query":query(cat,year)})
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/sparql-results+json"})
    with urllib.request.urlopen(req,timeout=15) as res:
        return json.load(res)["results"]["bindings"]

def parse(index,year,records):
    if not isinstance(records,list) or len(records)>=1000:
        raise ValueError("unexpected response size")
    for row in records:
        try:
            y,w,title,mid=(row[k]["value"] for k in ("year","win","title","id"))
            y,w,mid=int(y),int(w),int(mid)
            title=" ".join(title.split())
            if year-9<=y<=year and w in (0,1) and 0<mid<10**9 and 0<len(title)<=240:
                yield [index,y,w,title,mid]
        except (KeyError,ValueError,TypeError,AttributeError):
            continue

def merge(old, fresh, year):
    if not fresh:
        raise ValueError("No valid data. Keeping previous catalog.")
    result={}
    for r in old+fresh:
        k,y,w,title,mid=r
        if year-9<=y<=year:
            key=(k,y,mid)
            if key not in result or w>=result[key][2]:
                result[key]=r
    return sorted(result.values(),key=lambda r:(-r[1],-r[2],r[0],r[4]))

def compact(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(",",":"))

def publish(folder,now,new,missed):
    target=folder/"films.json"
    old=json.loads(target.read_text(encoding="utf8"))["rows"] if target.exists() else []
    rows=merge(old,new,now.year)
    if len(rows)>16000 or len(compact(rows).encode())>2500000:
        raise ValueError("Unusual response size")
    revision=hashlib.sha256(compact(rows).encode()).hexdigest()[:24]
    header={"schema":1,"revision":revision,"updated":int(now.timestamp()*1000),
            "count":len(rows),"missing":missed}
    target.write_text(compact({"revision":revision,"rows":rows}),encoding="utf8")
    (folder/"index.json").write_text(compact(header),encoding="utf8")
    print(len(rows),"records;",len({r[4] for r in rows}),"films; missing",missed)

def main():
    now=dt.datetime.now(dt.timezone.utc)
    fresh,missed=[],[]
    for i,cat in enumerate(CATS):
        if i:
            time.sleep(2)
        try:
            result=list(parse(i,now.year,fetch(cat,now.year)))
        except (OSError,ValueError,KeyError,TypeError) as exc:
            print(cat[0],type(exc).__name__,getattr(exc,"code",""),flush=True)
            if getattr(exc,"code",0) in (403,429):
                missed.extend(range(i,len(CATS)))
                break
            result=[]
        if not result:
            missed.append(i)
        print(cat[0],len(result),flush=True)
        fresh.extend(result)
    publish(ROOT,now,fresh,missed)

if __name__=="__main__":
    main()
