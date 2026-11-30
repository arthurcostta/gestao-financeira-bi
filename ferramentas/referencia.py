import csv, sys, collections, math
D = sys.argv[1]
def rd(n):
    with open(f"{D}/{n}", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
def c(s): return int(round(float(s) * 100))
def r(x): return f"{x/100:,.2f}"
lan = rd("fato_lancamentos.csv"); cats = {x["id_categoria"]: x for x in rd("dim_categoria.csv")}
contas = {x["id_conta"]: x for x in rd("dim_conta.csv")}
orc = rd("fato_orcamento.csv"); inv = rd("fato_investimentos.csv"); am = rd("fato_aportes_meta.csv"); metas = rd("dim_meta.csv")
CORTE = "2026-11-28"
APORTE_SUBS = {"Transferência para poupança", "Aporte em investimentos"}
def sel(mes=None, status="Realizado"):
    out = []
    for l in lan:
        if status and l["status"] != status: continue
        if mes and l["data"][:7] != mes: continue
        out.append(l)
    return out
def ind(mes=None, status="Realizado"):
    ls = sel(mes, status)
    entrou = sum(c(l["valor"]) for l in ls if cats[l["id_categoria"]]["tipo"] == "Receita")
    saiu = -sum(c(l["valor"]) for l in ls if cats[l["id_categoria"]]["tipo"] == "Despesa")
    guard = sum(c(l["valor"]) for l in ls if cats[l["id_categoria"]]["subcategoria"] in APORTE_SUBS and c(l["valor"]) > 0)
    return ls, entrou, saiu, guard
def show(mes, status="Realizado"):
    ls, e, s, g = ind(mes, status)
    pct = (100 * g / e) if e else None
    print(f"[{mes or 'periodo todo'} | {status}] entrou {r(e)} saiu {r(s)} sobrou {r(e-s)} guardado {r(g)} pct_guardei {('%.2f%%'%pct) if pct is not None else 'VAZIO'} (n={len(ls)})")
    return ls, e, s, g

print("=== 1-4: entrou/saiu/sobrou/% guardei ===")
for m in ("2026-03", "2026-01", "2026-11", "2025-11", "2026-12"):
    show(m)
show("2026-12", "Previsto")
# totais por ano
for ano in ("2025", "2026"):
    tot = [0, 0, 0]
    for mm in range(1, 13):
        m = f"{ano}-{mm:02d}"
        _, e, s, g = ind(m)
        tot[0] += e; tot[1] += s; tot[2] += g
    print(f"ANO {ano} (Realizado): entrou {r(tot[0])} saiu {r(tot[1])} sobrou {r(tot[0]-tot[1])} guardado {r(tot[2])} pct {100*tot[2]/tot[0]:.2f}%")

print("\n=== 5: orçamento x gasto por categoria ===")
def orc_cat(mes):
    d = collections.defaultdict(int)
    for o in orc:
        if o["mes_referencia"][:7] == mes:
            d[cats[o["id_categoria"]]["categoria"]] += c(o["valor_orcado"])
    return d
def gasto_cat(mes):
    d = collections.defaultdict(int)
    for l in sel(mes):
        if cats[l["id_categoria"]]["tipo"] == "Despesa":
            d[cats[l["id_categoria"]]["categoria"]] += -c(l["valor"])
    return d
for mes in ("2026-03", "2026-01", "2026-11"):
    o, g = orc_cat(mes), gasto_cat(mes)
    to = sum(o.values()); tg_com = sum(v for k, v in g.items() if k in o); tg_sem = sum(v for k, v in g.items() if k not in o)
    print(f"[{mes}] orçado {r(to)} | gasto em categorias COM orçamento {r(tg_com)} ({100*tg_com/to:.1f}% do orçado) | gasto SEM orçamento {r(tg_sem)} | gasto total {r(tg_com+tg_sem)} ({100*(tg_com+tg_sem)/to:.1f}%)")
    for k in sorted(set(o) | set(g)):
        ov, gv = o.get(k), g.get(k, 0)
        st = "Sem orçamento" if ov is None else ("Estourou" if gv > ov else "Dentro")
        print(f"   {k:20s} orçado {r(ov) if ov is not None else '-':>10s} gasto {r(gv):>10s} {st}")

print("\n=== top 5 onde mais gastei (categoria) 2026-03 e 2026-11 ===")
for mes in ("2026-03", "2026-11"):
    g = gasto_cat(mes); tot = sum(g.values())
    print(mes, [(k, r(v), f"{100*v/tot:.1f}%") for k, v in sorted(g.items(), key=lambda x: -x[1])[:5]])

print("\n=== 9-10: Essencial x Lazer x Guardado; Fixo x Variável (2026-03 e 2026-11) ===")
for mes in ("2026-03", "2026-11"):
    ls, e, s, g = ind(mes)
    ess = -sum(c(l["valor"]) for l in ls if cats[l["id_categoria"]]["tipo"] == "Despesa" and cats[l["id_categoria"]]["grupo"] == "Necessidades")
    des = -sum(c(l["valor"]) for l in ls if cats[l["id_categoria"]]["tipo"] == "Despesa" and cats[l["id_categoria"]]["grupo"] == "Desejos")
    fix = -sum(c(l["valor"]) for l in ls if cats[l["id_categoria"]]["tipo"] == "Despesa" and cats[l["id_categoria"]]["natureza"] == "Fixa")
    var = -sum(c(l["valor"]) for l in ls if cats[l["id_categoria"]]["tipo"] == "Despesa" and cats[l["id_categoria"]]["natureza"] == "Variável")
    print(f"[{mes}] entrou {r(e)} | Essencial {r(ess)} ({100*ess/e:.1f}%) Lazer {r(des)} ({100*des/e:.1f}%) Guardado {r(g)} ({100*g/e:.1f}%) Sobrou na conta {r(e-ess-des-g)} ({100*(e-ess-des-g)/e:.1f}%) | Fixo {r(fix)} ({100*fix/s:.1f}% do que saiu) Variável {r(var)} ({100*var/s:.1f}%) soma {r(fix+var)} = saiu {r(s)}")

print("\n=== 6: cartão - fatura aberta e limite livre (saldo acumulado até a data) ===")
def saldo_conta(cid, ate):
    t = c(contas[cid]["saldo_inicial"])
    for l in lan:
        if l["status"] == "Realizado" and l["id_conta"] == cid and l["data"] <= ate:
            t += c(l["valor"])
    return t
for cid in ("3", "4"):
    for ate in ("2026-03-31", "2026-11-28"):
        s = saldo_conta(cid, ate); lim = c(contas[cid]["limite_credito"])
        print(f"{contas[cid]['nome_conta']} até {ate}: fatura aberta {r(-s)} | limite {r(lim)} | limite livre {r(lim+s)}")

print("\n=== 7: metas (valor_inicial + aportes Realizados) ===")
for m in metas:
    ap = sum(c(a["valor"]) for a in am if a["id_meta"] == m["id_meta"] and a["status"] == "Realizado")
    cur = c(m["valor_inicial"]) + ap; alvo = c(m["valor_alvo"]); mens = c(m["aporte_mensal_planejado"])
    falta = max(alvo - cur, 0)
    meses = math.ceil(falta / mens) if mens else None
    print(f"{m['nome_meta']:26s} guardado {r(cur):>10s} de {r(alvo)} ({100*cur/alvo:.1f}%) falta {r(falta)} meses {meses} aporte mensal {r(mens)} data_alvo {m['data_alvo']}")

print("\n=== 8: guardado (poupança + investimentos) e rendimento ===")
for mes in ("2026-03", "2026-11"):
    ate = {"2026-03": "2026-03-31", "2026-11": "2026-11-28"}[mes]
    poup = saldo_conta("2", ate)
    inv_m = sum(c(i["saldo_final"]) for i in inv if i["mes_referencia"][:7] == mes)
    rend_m = sum(c(i["rendimento"]) for i in inv if i["mes_referencia"][:7] == mes)
    rend_ac = sum(c(i["rendimento"]) for i in inv if i["mes_referencia"][:7] <= mes)
    print(f"[{mes}] poupança {r(poup)} + investimentos {r(inv_m)} = guardado total {r(poup+inv_m)} | rendeu no mês {r(rend_m)} | rendeu acumulado {r(rend_ac)}")
    for cl in ("Renda fixa", "Ações", "FIIs", "Cripto"):
        v = sum(c(i["saldo_final"]) for i in inv if i["mes_referencia"][:7] == mes and i["classe_ativo"] == cl)
        if v: print(f"      {cl}: {r(v)}")
print("investimentos disponíveis até:", max(i["mes_referencia"] for i in inv))

print("\n=== previsto dez/2026 ===")
for tipo in ("Receita", "Despesa", "Transferência"):
    v = sum(c(l["valor"]) for l in sel("2026-12", "Previsto") if cats[l["id_categoria"]]["tipo"] == tipo and (tipo != "Transferência" or c(l["valor"]) > 0))
    print(tipo, r(v))
print("lançamentos Previsto no total:", len(sel(None, "Previsto")))
