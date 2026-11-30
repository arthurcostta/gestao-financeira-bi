import csv, sys, collections
from datetime import date
D = sys.argv[1]
def rd(n):
    with open(f"{D}/{n}", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
def cents(s):
    return int(round(float(s) * 100))
HOJE = "2026-11-28"
lan = rd("fato_lancamentos.csv"); contas = rd("dim_conta.csv"); cats = rd("dim_categoria.csv")
metas = rd("dim_meta.csv"); cal = rd("dim_calendario.csv"); orc = rd("fato_orcamento.csv")
inv = rd("fato_investimentos.csv"); am = rd("fato_aportes_meta.csv")
ok = True
def chk(nome, cond, det=""):
    global ok
    print(("OK   " if cond else "FALHA"), nome, det)
    ok = ok and cond
for n, r in [("lan", lan), ("contas", contas), ("cats", cats), ("metas", metas), ("cal", cal), ("orc", orc), ("inv", inv), ("am", am)]:
    print(n, len(r))
ids = {l["id_lancamento"] for l in lan}
chk("ids unicos", len(ids) == len(lan))
chk("sem nulos em chaves", all(l[k] for l in lan for k in ("id_lancamento","data","id_conta","id_categoria","valor","status")))
cid = {c["id_conta"] for c in contas}; catid = {c["id_categoria"] for c in cats}
chk("FK conta", all(l["id_conta"] in cid for l in lan))
chk("FK categoria", all(l["id_categoria"] in catid for l in lan))
datas = {c["data"] for c in cal}
chk("FK data calendario", all(l["data"] in datas for l in lan) and all(l["data_competencia"] in datas for l in lan))
chk("FK orc", all(o["id_categoria"] in catid and o["mes_referencia"] in datas for o in orc))
chk("datas no intervalo", min(l["data"] for l in lan) >= "2025-01-01" and max(l["data"] for l in lan) <= "2026-12-31")
chk("status coerente", all((l["status"] == "Realizado") == (l["data"] <= HOJE) for l in lan))
# transferencias
tr = collections.defaultdict(list)
for l in lan:
    if l["id_transferencia"]: tr[l["id_transferencia"]].append(cents(l["valor"]))
chk("transferencias 2 pernas somam 0", all(len(v) == 2 and sum(v) == 0 for v in tr.values()), f"({len(tr)} transf.)")
# saldos
cat_tipo = {c["id_categoria"]: c["tipo"] for c in cats}
saldo = {c["id_conta"]: cents(c["saldo_inicial"]) for c in contas}
min_saldo = {k: v for k, v in saldo.items()}
acum = dict(saldo)
for l in sorted(lan, key=lambda x: (x["data"], int(x["id_lancamento"]))):
    if l["status"] == "Realizado":
        acum[l["id_conta"]] += cents(l["valor"])
        min_saldo[l["id_conta"]] = min(min_saldo[l["id_conta"]], acum[l["id_conta"]])
print("Saldo final realizado por conta:", {k: acum[k]/100 for k in acum})
print("Saldo minimo por conta:", {k: min_saldo[k]/100 for k in min_saldo})
chk("corrente nunca abaixo de 0", min_saldo["1"] >= 0)
chk("carteira nunca abaixo de 0", min_saldo["5"] >= 0)
# cartoes: saldo = -(compras nao pagas)
# investimentos: saldo_final = ini + aporte + rend e encadeado
prev = {}
enc = True
for r in inv:
    k = (r["id_conta"], r["classe_ativo"])
    if cents(r["saldo_inicial"]) + cents(r["aporte"]) + cents(r["rendimento"]) != cents(r["saldo_final"]): enc = False
    if k in prev and prev[k] != cents(r["saldo_inicial"]): enc = False
    prev[k] = cents(r["saldo_final"])
chk("investimentos encadeados", enc)
chk("saldos investimento >= 0", all(cents(r["saldo_final"]) >= 0 for r in inv))
# aportes de investimento = transferencias realizadas
for conta in ("6", "7"):
    por_mes = collections.defaultdict(int)
    for l in lan:
        if l["id_conta"] == conta and l["id_transferencia"] and l["status"] == "Realizado":
            por_mes[l["data"][:7]] += cents(l["valor"])
    inv_mes = collections.defaultdict(int)
    for r in inv:
        if r["id_conta"] == conta: inv_mes[r["mes_referencia"][:7]] += cents(r["aporte"])
    chk(f"aporte conta {conta} = transferencias", all(por_mes.get(m, 0) == inv_mes[m] for m in inv_mes) and all(m in inv_mes for m in por_mes))
# aportes_meta = transferencias
por_t = {l["id_transferencia"]: cents(l["valor"]) for l in lan if l["id_transferencia"] and cents(l["valor"]) > 0}
chk("aportes_meta casam com transferencias", all(por_t.get(a["id_transferencia"]) == cents(a["valor"]) for a in am))
# resumo mensal
rec = collections.defaultdict(int); des = collections.defaultdict(int); poup = collections.defaultdict(int)
for l in lan:
    if l["status"] != "Realizado": continue
    m = l["data"][:7]; v = cents(l["valor"]); t = cat_tipo[l["id_categoria"]]
    if t == "Receita": rec[m] += v
    elif t == "Despesa": des[m] += v
    # aportes (saida de corrente em transferencias de poupanca/aporte)
sub = {c["id_categoria"]: c["subcategoria"] for c in cats}
for l in lan:
    if l["status"] == "Realizado" and l["id_conta"] == "1" and sub[l["id_categoria"]] in ("Aporte em investimentos", "Transferência para poupança"):
        poup[l["data"][:7]] += -cents(l["valor"])
print("mes      receita   despesa   poupado  sobra%")
tr_, td_, tp_ = 0, 0, 0
for m in sorted(rec):
    r, d, p = rec[m]/100, -des[m]/100, poup[m]/100
    print(m, f"{r:9.2f} {d:9.2f} {p:8.2f}  {100*(r-d)/r:5.1f}%")
    tr_ += r; td_ += d; tp_ += p
n = len(rec)
print(f"media receita {tr_/n:.2f} despesa {td_/n:.2f} poupanca {tp_/n:.2f} ({100*tp_/tr_:.1f}% da renda)")
print("TUDO OK" if ok else "HA FALHAS")
