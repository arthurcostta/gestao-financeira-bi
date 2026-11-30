import json, sys, os, glob, urllib.request, urllib.parse
from jsonschema import Draft7Validator, Draft202012Validator, validators
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7, DRAFT202012

REP = sys.argv[1]
cache = {}
def baixar(url):
    if url not in cache:
        with urllib.request.urlopen(url, timeout=30) as r:
            cache[url] = json.loads(r.read().decode("utf-8"))
    return cache[url]

def retrieve(uri):
    return Resource.from_contents(baixar(uri), default_specification=DRAFT7)

registry = Registry(retrieve=retrieve)

def validar(arq):
    d = json.load(open(arq, encoding="utf-8"))
    url = d.get("$schema")
    if not url:
        return ["(sem $schema)"]
    sch = baixar(url)
    cls = validators.validator_for(sch, default=Draft7Validator)
    v = cls(sch, registry=registry)
    erros = []
    for e in sorted(v.iter_errors(d), key=lambda e: list(e.absolute_path)):
        caminho = "/".join(str(p) for p in e.absolute_path)
        erros.append(f"{caminho}: {e.message[:300]}")
    return erros

arquivos = [os.path.join(REP, "definition", "report.json"), os.path.join(REP, "definition", "pages", "pages.json")]
arquivos += glob.glob(os.path.join(REP, "definition", "pages", "*", "page.json"))
arquivos += glob.glob(os.path.join(REP, "definition", "bookmarks", "*.json"))
arquivos += glob.glob(os.path.join(REP, "definition", "pages", "*", "visuals", "*", "visual.json"))
total = 0
for a in arquivos:
    try:
        er = validar(a)
    except Exception as ex:
        er = [f"EXCECAO {type(ex).__name__}: {str(ex)[:300]}"]
    rel = a[len(REP):]
    if er:
        total += len(er)
        print("FALHA", rel)
        for x in er[:6]: print("    ", x)
    else:
        print("ok   ", rel)
print("erros:", total)
