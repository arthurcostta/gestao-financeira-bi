#!/usr/bin/env python3
"""Reconciliação independente: calcula, direto dos CSVs, o esperado de cada mês e gera uma consulta DAX
(DATATABLE + diferenças) para rodar no modelo. Também imprime os totais de referência de dezembro (previsto).
Uso: python reconciliar.py <pasta dos CSVs> [dax|ref]"""
import csv, sys, collections, calendar, datetime

D = sys.argv[1].rstrip("/\\")
MODO = sys.argv[2] if len(sys.argv) > 2 else "dax"
CORTE = "2026-11-28"
MES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]

def rd(n):
    with open(f"{D}/{n}", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
def c(s): return int(round(float(s) * 100))

lan = rd("fato_lancamentos.csv"); cats = {x["id_categoria"]: x for x in rd("dim_categoria.csv")}
contas = {x["id_conta"]: x for x in rd("dim_conta.csv")}
orc = rd("fato_orcamento.csv"); inv = rd("fato_investimentos.csv")
APORTES = {"Transferência para poupança", "Aporte em investimentos"}

def fim_mes(ano, mes):
    return min(f"{ano}-{mes:02d}-{calendar.monthrange(ano, mes)[1]:02d}", CORTE)

def saldo_conta(cid, ate):
    t = c(contas[cid]["saldo_inicial"])
    for l in lan:
        if l["status"] == "Realizado" and l["id_conta"] == cid and l["data"] <= ate:
            t += c(l["valor"])
    return t

def mes_ref(ano, mes):
    ls = [l for l in lan if l["status"] == "Realizado" and l["data"][:7] == f"{ano}-{mes:02d}"]
    tipo = lambda l: cats[l["id_categoria"]]["tipo"]
    ent = sum(c(l["valor"]) for l in ls if tipo(l) == "Receita")
    sai = -sum(c(l["valor"]) for l in ls if tipo(l) == "Despesa")
    gua = sum(c(l["valor"]) for l in ls if cats[l["id_categoria"]]["subcategoria"] in APORTES and c(l["valor"]) > 0)
    ess = -sum(c(l["valor"]) for l in ls if tipo(l) == "Despesa" and cats[l["id_categoria"]]["grupo"] == "Necessidades")
    laz = -sum(c(l["valor"]) for l in ls if tipo(l) == "Despesa" and cats[l["id_categoria"]]["grupo"] == "Desejos")
    fix = -sum(c(l["valor"]) for l in ls if tipo(l) == "Despesa" and cats[l["id_categoria"]]["natureza"] == "Fixa")
    var = -sum(c(l["valor"]) for l in ls if tipo(l) == "Despesa" and cats[l["id_categoria"]]["natureza"] == "Variável")
    # orçamento: por subcategoria (id) e por categoria (nome), como o modelo
    ref_orc = f"{ano}-{mes:02d}"
    o_id = {o["id_categoria"]: c(o["valor_orcado"]) for o in orc if o["mes_referencia"][:7] == ref_orc}
    gasto_id = collections.defaultdict(int)
    for l in ls:
        if tipo(l) == "Despesa": gasto_id[l["id_categoria"]] += -c(l["valor"])
    orc_tot = sum(o_id.values())
    gor = sum(gasto_id.get(i, 0) for i in o_id)
    o_cat, g_cat = collections.defaultdict(int), collections.defaultdict(int)
    for i, v in o_id.items():
        o_cat[cats[i]["categoria"]] += v
        g_cat[cats[i]["categoria"]] += gasto_id.get(i, 0)
    nest = sum(1 for k in o_cat if g_cat[k] > o_cat[k])
    ate = fim_mes(ano, mes)
    poup = sum(saldo_conta(i, ate) for i, x in contas.items() if x["tipo_conta"] == "Poupança")
    inv_m = sum(c(i["saldo_final"]) for i in inv if i["mes_referencia"][:7] == ref_orc)
    gdo = poup + inv_m
    rac = sum(c(i["rendimento"]) for i in inv if i["mes_referencia"][:7] <= ref_orc)
    rme = sum(c(i["rendimento"]) for i in inv if i["mes_referencia"][:7] == ref_orc)
    fat = sum(max(0, -saldo_conta(i, ate)) for i, x in contas.items() if x["tipo_conta"] == "Cartão de Crédito")
    lim = sum(c(x["limite_credito"]) for x in contas.values() if x["tipo_conta"] == "Cartão de Crédito")
    f = lambda v: round(v / 100, 2)
    return dict(ent=f(ent), sai=f(sai), sob=f(ent - sai), gua=f(gua), pct=(gua / ent if ent else 0), ess=f(ess), laz=f(laz),
                fix=f(fix), var=f(var), orc=f(orc_tot), gor=f(gor), nest=nest, gdo=f(gdo), rac=f(rac), rme=f(rme), fat=f(fat), liv=f(lim - fat))

COLS = ["ent", "sai", "sob", "gua", "pct", "ess", "laz", "fix", "var", "orc", "gor", "nest", "gdo", "rac", "rme", "fat", "liv"]
linhas = []
for ano in (2025, 2026):
    for mes in range(1, 13):
        if f"{ano}-{mes:02d}" > "2026-11": continue
        linhas.append((f"{MES[mes-1]}/{ano}", mes_ref(ano, mes)))

if MODO == "ref":
    for k, r in linhas: print(k, r)
    # dezembro previsto
    pv = [l for l in lan if l["status"] == "Previsto"]
    tipo = lambda l: cats[l["id_categoria"]]["tipo"]
    print("previsto: entrar", sum(c(l["valor"]) for l in pv if tipo(l) == "Receita") / 100,
          "sair", -sum(c(l["valor"]) for l in pv if tipo(l) == "Despesa") / 100,
          "guardar", sum(c(l["valor"]) for l in pv if cats[l["id_categoria"]]["subcategoria"] in APORTES and c(l["valor"]) > 0) / 100)
    sys.exit()

def num(v): return repr(float(v)) if not isinstance(v, int) else f"{v}.0"
tabela = ", ".join("{" + f'"{k}", ' + ", ".join(num(r[x]) for x in COLS) + "}" for k, r in linhas)
tipos = ", ".join(f'"{x}", DOUBLE' for x in COLS)
MED = dict(ent="[Quanto entrou]", sai="[Quanto saiu]", sob="[Quanto sobrou]", gua="[Guardei no mês]", pct="[% do que entrou que guardei]",
           ess="[Essencial]", laz="[Lazer e desejos]", fix="[Gasto fixo]", var="[Gasto variável]", orc="[Orçamento do mês]",
           gor="[Gasto com orçamento]", nest='COUNTROWS(FILTER(VALUES(dim_categoria[categoria]), [Selo do orçamento] = "Estourou"))',
           gdo="[Quanto tenho guardado]", rac="[Quanto rendeu (acumulado)]", rme="[Quanto rendeu no período]",
           fat="[Fatura em aberto]", liv="[Limite que ainda posso usar]")
adds = ", ".join(f'"d_{x}", ABS(COALESCE(CALCULATE({MED[x]}, TREATAS({{[k]}}, dim_calendario[mes_ano])), 0) - [{x}])' for x in COLS)
tol = lambda x: "0.00005" if x == "pct" else "0.005"
rows = ", ".join(f'"{x}", COUNTROWS(FILTER(r, [d_{x}] > {tol(x)}))' for x in COLS)
mx = ", ".join(f'"max_{x}", MAXX(r, [d_{x}])' for x in COLS)
Q_DAX = (f"EVALUATE VAR esp = DATATABLE(\"k\", STRING, {tipos}, {{{tabela}}}) VAR r = ADDCOLUMNS(esp, {adds}) RETURN ROW(\"meses\", COUNTROWS(r), {rows}, {mx})")
if MODO == "dax": print(Q_DAX)

# ----------------------------------------------------------------- camada visual
from decimal import Decimal, ROUND_HALF_UP
def arred(x, casas=0):
    q = Decimal(1).scaleb(-casas)
    return Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP)
def brl(v, decimais=2):
    s = f"{abs(float(arred(v, decimais))):,.{decimais}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("−R$ " if v < 0 else "R$ ") + s
def pct0(x): return f"{int(arred(x * 100))}%"

def consulta_visual():
    chk = []
    for ano, mes in ((2026, 11), (2025, 3)):
        m = mes_ref(ano, mes); k = f"{MES[mes-1]}/{ano}"
        e, s = m["ent"], m["sai"]
        add = lambda med, sub: chk.append((k, med, sub))
        add("HTML: Quanto entrou", brl(e))
        add("HTML: Quanto saiu", brl(s)); add("HTML: Quanto saiu", f"--t:{int(arred(s / e * 100))}'")
        add("HTML: Quanto sobrou", brl(m["sob"])); add("HTML: Quanto sobrou", f"--t:{int(arred(max(m['sob'] / e, 0) * 100))}'")
        add("HTML: Guardei", brl(m["gua"])); add("HTML: Guardei", f"--t:{int(arred(m['pct'] * 100))}'")
        sobra = round(e - s - m["gua"], 2)
        for val in (m["ess"], m["laz"], m["gua"], sobra):
            add("HTML: Para onde foi o dinheiro", brl(val)); add("HTML: Para onde foi o dinheiro", pct0(val / e))
        add("HTML: Aviso do orçamento", brl(m["gor"])); add("HTML: Aviso do orçamento", brl(m["orc"]))
        add("HTML: Aviso do orçamento", f"{m['nest']} categorias estouraram")
        add("HTML: Fixo e variável", brl(m["fix"])); add("HTML: Fixo e variável", brl(m["var"]))
        add("HTML: Orçado do mês", brl(m["orc"])); add("HTML: Gasto no orçamento", brl(m["gor"]))
        add("HTML: Quanto tenho guardado", brl(m["gdo"])); add("HTML: Quanto rendeu", brl(m["rac"]))
        ate = fim_mes(ano, mes)
        for i in ("3", "4"):
            f = max(0, -saldo_conta(i, ate)); lim = c(contas[i]["limite_credito"])
            add("HTML: Cartões", brl(f / 100)); add("HTML: Cartões", brl((lim - f) / 100))
    pv = [l for l in lan if l["status"] == "Previsto"]
    tipo = lambda l: cats[l["id_categoria"]]["tipo"]
    add("HTML: Ainda previsto", brl(sum(c(l["valor"]) for l in pv if tipo(l) == "Receita") / 100))
    add("HTML: Ainda previsto", brl(-sum(c(l["valor"]) for l in pv if tipo(l) == "Despesa") / 100))
    return montar_consulta(chk)

def montar_consulta(chk):
    """chk: lista de (mês 'Nov/2026', medida HTML, trecho esperado). Gera a consulta DAX que confere cada trecho no contexto do mês."""
    meds = sorted({x[1] for x in chk})
    idx = {m_: i + 1 for i, m_ in enumerate(meds)}
    q = lambda t: t.replace('"', '""')
    dados = ", ".join('{"%s", %d, "%s"}' % (k, idx[med], q(sub)) for k, med, sub in chk)
    sw = ", ".join(f"{idx[m_]}, [{m_}]" for m_ in meds)
    return ('EVALUATE VAR t = DATATABLE("k", STRING, "m", INTEGER, "sub", STRING, {' + dados + '}) '
            'VAR r = ADDCOLUMNS(t, "ok", VAR i = [m] VAR sb = [sub] VAR kk = [k] RETURN CALCULATE(CONTAINSSTRING(SWITCH(i, ' + sw + '), sb), TREATAS({kk}, dim_calendario[mes_ano]))) '
            'RETURN ROW("verificacoes", COUNTROWS(r), "falhas", COUNTROWS(FILTER(r, NOT [ok])), '
            '"lista", CONCATENATEX(FILTER(r, NOT [ok]), [k] & " m" & [m] & " " & [sub], " | "))')

# ----------------------------------------------------------------- pop-ups ao passar o mouse
def soma_sub(ano, mes, tipo_, filtro=lambda ct: True, status="Realizado", mensal=True, conta=None):
    """Soma por subcategoria (valor positivo = saída para Despesa, entrada para Receita), calculada direto dos CSVs."""
    d = collections.defaultdict(int)
    for l in lan:
        if l["status"] != status: continue
        if mensal and l["data"][:7] != f"{ano}-{mes:02d}": continue
        if conta and l["id_conta"] != conta: continue
        ct = cats[l["id_categoria"]]
        if ct["tipo"] == tipo_ and filtro(ct):
            d[ct["subcategoria"]] += (-c(l["valor"]) if tipo_ == "Despesa" else c(l["valor"]))
    return {k: v for k, v in d.items() if v != 0}

def topo(d, n):
    return sorted(d.items(), key=lambda kv: (-kv[1], kv[0]))[:n]

def fr(nome, valor, cls=None, fmt=brl):
    """Trecho de uma linha .kr: <span>nome</span><b [class]>valor</b>."""
    b = f"<b class='{cls}'>" if cls else "<b>"
    return f"<span>{nome}</span>{b}{fmt(valor / 100)}</b>"

def chk_popup():
    chk = []
    NOMES_MES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    for ano, mes in ((2026, 11), (2025, 3), (2025, 8)):
        k = f"{MES[mes-1]}/{ano}"; m = mes_ref(ano, mes)
        add = lambda med, sub: chk.append((k, med, sub))
        e, s = round(m["ent"] * 100), round(m["sai"] * 100)
        ent_sub = soma_sub(ano, mes, "Receita"); sai_sub = soma_sub(ano, mes, "Despesa")
        # cartões de número, página 1
        for nome, v in topo(ent_sub, 4): add("HTML: Quanto entrou", fr(nome, v))
        for nome, v in topo(sai_sub, 4): add("HTML: Quanto saiu", fr(nome, v))
        add("HTML: Quanto sobrou", fr("Entrou", e, "pos")); add("HTML: Quanto sobrou", f"<span>Saiu</span><b class='neg'>− {brl(s / 100)}</b>")
        add("HTML: Quanto sobrou", fr("Sobrou", e - s, "neg" if e - s < 0 else "acc"))
        gp = sum(c(l["valor"]) for l in lan if l["status"] == "Realizado" and l["data"][:7] == f"{ano}-{mes:02d}" and cats[l["id_categoria"]]["subcategoria"] == "Transferência para poupança" and c(l["valor"]) > 0)
        gi = sum(c(l["valor"]) for l in lan if l["status"] == "Realizado" and l["data"][:7] == f"{ano}-{mes:02d}" and cats[l["id_categoria"]]["subcategoria"] == "Aporte em investimentos" and c(l["valor"]) > 0)
        add("HTML: Guardei", fr("Poupança", gp, "vio")); add("HTML: Guardei", fr("Investimentos", gi, "vio"))
        # rosca
        ess_sub = soma_sub(ano, mes, "Despesa", lambda ct: ct["grupo"] == "Necessidades"); laz_sub = soma_sub(ano, mes, "Despesa", lambda ct: ct["grupo"] == "Desejos")
        for nome, v in topo(ess_sub, 5): add("HTML: Para onde foi o dinheiro", fr(nome, v))
        for nome, v in topo(laz_sub, 5): add("HTML: Para onde foi o dinheiro", fr(nome, v))
        add("HTML: Para onde foi o dinheiro", f"Essencial: {pct0(m['ess'] / m['ent'])} do que entrou")
        add("HTML: Para onde foi o dinheiro", f"Lazer e desejos: {pct0(m['laz'] / m['ent'])} do que entrou")
        add("HTML: Para onde foi o dinheiro", f"Você guardou {pct0(m['gua'] / m['ent'])} do que entrou")
        gua = round(m["gua"] * 100); sob = e - s - gua
        add("HTML: Para onde foi o dinheiro", fr("Poupança", gp, "vio")); add("HTML: Para onde foi o dinheiro", fr("Investimentos", gi, "vio"))
        add("HTML: Para onde foi o dinheiro", f"<span>Guardei</span><b class='vio'>− {brl(gua / 100)}</b>")
        add("HTML: Para onde foi o dinheiro", fr("Ficou na conta", sob, "neg" if sob < 0 else "acc"))
        # fixo e variável (página 2)
        for nome, v in topo(soma_sub(ano, mes, "Despesa", lambda ct: ct["natureza"] == "Fixa"), 5): add("HTML: Fixo e variável", fr(nome, v))
        for nome, v in topo(soma_sub(ano, mes, "Despesa", lambda ct: ct["natureza"] == "Variável"), 5): add("HTML: Fixo e variável", fr(nome, v))
        # orçamento (página 3): por categoria, como o modelo
        ref = f"{ano}-{mes:02d}"
        o_id = {o["id_categoria"]: c(o["valor_orcado"]) for o in orc if o["mes_referencia"][:7] == ref}
        gasto_id = collections.defaultdict(int)
        for l in lan:
            if l["status"] == "Realizado" and l["data"][:7] == ref and cats[l["id_categoria"]]["tipo"] == "Despesa": gasto_id[l["id_categoria"]] += -c(l["valor"])
        o_cat, g_cat = collections.defaultdict(int), collections.defaultdict(int)
        for i_, v in o_id.items():
            o_cat[cats[i_]["categoria"]] += v; g_cat[cats[i_]["categoria"]] += gasto_id.get(i_, 0)
        for nome, v in topo(o_cat, 4): add("HTML: Orçado do mês", fr(nome, v))
        for nome, v in topo(g_cat, 4):
            add("HTML: Gasto no orçamento", f"<span>{nome}</span><b>{brl(v / 100)} <span class='unit'>de {brl(o_cat[nome] / 100)}</span></b>")
        est = {n_: g_cat[n_] - o_cat[n_] for n_ in o_cat if g_cat[n_] > o_cat[n_]}
        for nome, v in topo(est, 4): add("HTML: Categorias estouradas", f"<span>{nome}</span><b><span class='neg'>+{brl(v / 100)} acima</span></b>")
        pcts = {n_: g_cat[n_] / o_cat[n_] for n_ in o_cat if o_cat[n_] > 0}
        for nome, p in sorted(pcts.items(), key=lambda kv: -kv[1])[:3]:
            cl = "neg" if p > 1 else ("warn" if p >= 0.9 else "pos")
            add("HTML: Aviso do orçamento", f"<span>{nome}</span><b><span class='{cl}'>{pct0(p)}</span> <span class='unit'>R$ {brl(g_cat[nome] / 100)[3:]} de {brl(o_cat[nome] / 100)[3:]}</span></b>")
        # balões das linhas do orçamento: subcategorias de cada categoria
        por_cat = collections.defaultdict(dict)
        for l in lan:
            if l["status"] == "Realizado" and l["data"][:7] == ref and cats[l["id_categoria"]]["tipo"] == "Despesa":
                ct = cats[l["id_categoria"]]
                por_cat[ct["categoria"]][ct["subcategoria"]] = por_cat[ct["categoria"]].get(ct["subcategoria"], 0) - c(l["valor"])
        for cat_, d in por_cat.items():
            for nome, v in topo({a: b for a, b in d.items() if b != 0}, 4): add("HTML: Orçamento por categoria", fr(nome, v))
        # balões dos cartões: top 3 compras do mês por cartão e uso do limite
        ate = fim_mes(ano, mes)
        for cid in ("3", "4"):
            f_ = max(0, -saldo_conta(cid, ate)); lim = c(contas[cid]["limite_credito"])
            add("HTML: Cartões", f"Você usou {pct0(f_ / lim)} do limite")
            for nome, v in topo(soma_sub(ano, mes, "Despesa", conta=cid), 3): add("HTML: Cartões", fr(nome, v))
        # guardado e rendimento (página 4)
        inv_m = sum(c(i["saldo_final"]) for i in inv if i["mes_referencia"][:7] == ref)
        gdo = round(m["gdo"] * 100)
        add("HTML: Quanto tenho guardado", fr("Poupança", gdo - inv_m, "vio")); add("HTML: Quanto tenho guardado", fr("Investimentos", inv_m, "vio"))
        add("HTML: Quanto rendeu", fr("Rendeu neste período", round(m["rme"] * 100), "pos")); add("HTML: Quanto rendeu", fr("Rendeu desde o início", round(m["rac"] * 100), "pos"))
        add("HTML: Quanto rendeu", fr("Dinheiro investido hoje", inv_m))
    # previsto (todos os lançamentos previstos) e metas (plano de cada meta)
    k = "Nov/2026"
    for nome, v in topo(soma_sub(0, 0, "Receita", status="Previsto", mensal=False), 4): chk.append((k, "HTML: Ainda previsto", fr(nome, v)))
    for nome, v in topo(soma_sub(0, 0, "Despesa", status="Previsto", mensal=False), 5): chk.append((k, "HTML: Ainda previsto", fr(nome, v)))
    gpp = sum(c(l["valor"]) for l in lan if l["status"] == "Previsto" and cats[l["id_categoria"]]["subcategoria"] == "Transferência para poupança" and c(l["valor"]) > 0)
    gip = sum(c(l["valor"]) for l in lan if l["status"] == "Previsto" and cats[l["id_categoria"]]["subcategoria"] == "Aporte em investimentos" and c(l["valor"]) > 0)
    chk.append((k, "HTML: Ainda previsto", fr("Poupança", gpp, "vio"))); chk.append((k, "HTML: Ainda previsto", fr("Investimentos", gip, "vio")))
    mm = lambda d: f"{MES[int(d[5:7]) - 1].lower()}/{d[:4]}"
    for mt in rd("dim_meta.csv"):
        chk.append((k, "HTML: Metas", f"<span>Começou em</span><b>{mm(mt['data_inicio'])}</b>"))
        chk.append((k, "HTML: Metas", fr("Já tinha guardado", c(mt["valor_inicial"]))))
        chk.append((k, "HTML: Metas", fr("Aporte planejado por mês", c(mt["aporte_mensal_planejado"]))))
        chk.append((k, "HTML: Metas", f"<span>Prazo combinado</span><b>{mm(mt['data_alvo'])}</b>"))
    import os
    if os.environ.get("CONTROLE_ERRO"):          # teste de controle: um valor errado de propósito precisa ser detectado
        chk.append(("Nov/2026", "HTML: Quanto entrou", fr("Salário líquido", 400001)))
    return chk

def consulta_popup(): return montar_consulta(chk_popup())

def chk_grafico():
    """Pop-up de cada mês nos 3 gráficos: título (mês por extenso) e os valores de cada linha, conferidos no bloco do mês."""
    NOMES_MES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    chk = []
    for i, (k, r) in enumerate(linhas, start=1):
        mes = MES.index(k[:3]) + 1; ano = int(k[4:])
        nome = f">{NOMES_MES[mes - 1]} {ano}</text>"
        for med in (1, 2):
            for t in (nome, f">{brl(r['ent'])}</text>", f">{brl(r['sai'])}</text>", f">{brl(r['sob'])}</text>"): chk.append((med, i, t))
        for t in (nome, f">{brl(r['gdo'])}</text>", f">{brl(r['gua'])}</text>", f">{brl(r['rme'])}</text>"): chk.append((3, i, t))
    return chk

def consulta_popup_grafico():
    chk = chk_grafico()
    q = lambda t: t.replace('"', '""')
    dados = ", ".join('{%d, %d, "%s"}' % (m_, i, q(t)) for m_, i, t in chk)
    return ('EVALUATE VAR t = DATATABLE("m", INTEGER, "i", INTEGER, "sub", STRING, {' + dados + '}) '
            'VAR r = ADDCOLUMNS(t, "ok", VAR h = SWITCH([m], 1, [HTML: Mês a mês], 2, [HTML: Mês a mês (grande)], [HTML: Evolução do guardado]) '
            'RETURN CONTAINSSTRING(PATHITEM(SUBSTITUTE(h, "<g class=\'pt\'>", "|"), [i] + 1, TEXT), [sub])) '
            'RETURN ROW("verificacoes", COUNTROWS(r), "falhas", COUNTROWS(FILTER(r, NOT [ok])), '
            '"lista", CONCATENATEX(FILTER(r, NOT [ok]), [m] & " mês" & [i] & " " & [sub], " | "))')

if MODO == "popup": print(consulta_popup())
if MODO == "popup_grafico": print(consulta_popup_grafico())

def consulta_grafico():
    """Coordenadas esperadas dos pontos do gráfico mês a mês (W=950, H=280), calculadas de forma independente."""
    W, H, ML, MR, MT, MB = 950, 280, 74, 22, 16, 36
    cw, ch = W - ML - MR, H - MT - MB
    vmax = max(max(r["ent"], r["sai"]) for _, r in linhas)
    import math
    mag = 10 ** int(math.floor(math.log10(vmax)))
    stp = math.ceil((vmax / 4) / (mag / 2)) * (mag / 2)
    topv = 4 * stp
    n = len(linhas)
    f1 = lambda v: str(arred(v, 1))
    pares = []
    for i, (k, r) in enumerate(linhas, start=1):
        x = ML + (i - 1) * cw / (n - 1)
        pares.append((f"{k} entrou", f1(x) + "," + f1(MT + ch - r["ent"] / topv * ch)))
        pares.append((f"{k} saiu", f1(x) + "," + f1(MT + ch - r["sai"] / topv * ch)))
    dados = ", ".join('{"%s", "%s"}' % (i, p) for i, p in pares)
    return ('EVALUATE VAR h = [HTML: Mês a mês] VAR t = DATATABLE("id", STRING, "p", STRING, {' + dados + '}) '
            'VAR r = ADDCOLUMNS(t, "ok", CONTAINSSTRING(h, " " & [p] & " ") || CONTAINSSTRING(h, "\'" & [p] & " ") || CONTAINSSTRING(h, " " & [p] & "\'")) '
            'RETURN ROW("pontos", COUNTROWS(r), "falhas", COUNTROWS(FILTER(r, NOT [ok])), "lista", CONCATENATEX(FILTER(r, NOT [ok]), [id], " | "), "escala_topo", ' + str(topv) + ')')

if MODO == "visual": print(consulta_visual())
if MODO == "grafico": print(consulta_grafico())


# ----------------------------------------------------------------- execução automática (lê o HTML de cada medida no Desktop e confere em Python)
def rodar_dax(consulta, porta):
    import subprocess, tempfile, json, os
    ps1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "consultar_modelo.ps1")
    with tempfile.TemporaryDirectory() as td:
        q_, o_ = os.path.join(td, "q.dax"), os.path.join(td, "o.json")
        open(q_, "w", encoding="utf-8").write(consulta)
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, "-porta", str(porta), "-consulta", q_, "-saida", o_], capture_output=True, text=True)
        if not os.path.exists(o_): raise SystemExit("consulta falhou: " + r.stdout[-400:] + r.stderr[-400:])
        return json.load(open(o_, encoding="utf-8"))

def popup_real(porta):
    falhas = total = 0
    chk = chk_popup()
    for k in sorted({x[0] for x in chk}):
        meds = sorted({x[1] for x in chk if x[0] == k})
        campos = ", ".join(f'"m{i}", [{m_}]' for i, m_ in enumerate(meds))
        lin = rodar_dax(f'EVALUATE CALCULATETABLE(ROW({campos}), TREATAS({{"{k}"}}, dim_calendario[mes_ano]))', porta)[0]
        html = {m_: lin[f"[m{i}]"] for i, m_ in enumerate(meds)}
        for kk, med, sub in chk:
            if kk != k: continue
            total += 1
            if sub not in html[med]:
                falhas += 1; print("FALHA", k, med, "|", sub)
    # gráficos: bloco de cada mês
    gr = rodar_dax('EVALUATE ROW("m1", [HTML: Mês a mês], "m2", [HTML: Mês a mês (grande)], "m3", [HTML: Evolução do guardado])', porta)[0]
    blocos = {m_: gr[f"[m{m_}]"].split("<g class='pt'>") for m_ in (1, 2, 3)}
    for m_, i, t_ in chk_grafico():
        total += 1
        if t_ not in blocos[m_][i]:
            falhas += 1; print("FALHA gráfico", m_, "mês", i, "|", t_)
    # cartão "Progresso das metas" (menu): cada meta precisa ter o mesmo percentual da linha correspondente da página 4
    import re
    lin = rodar_dax('EVALUATE CALCULATETABLE(ROW("a", [HTML: Metas], "b", [HTML: Menu - Progresso das metas]), TREATAS({"Nov/2026"}, dim_calendario[mes_ano]))', porta)[0]
    linhas_metas = re.findall(r"<div class='mn'>([^<]+)</div>.*?\((\d+)%\)", lin["[a]"])
    for nome, p_ in linhas_metas:
        total += 1
        if f"<span>{nome}</span><b>{p_}%</b>" not in lin["[b]"]:
            falhas += 1; print("FALHA menu das metas", nome, p_)
    if len(linhas_metas) != 4: falhas += 1; print("FALHA: esperava 4 metas, achei", len(linhas_metas))
    print(f"popups: {total} verificações, {falhas} falhas")
    return falhas

if MODO == "popup_real":
    sys.exit(1 if popup_real(int(sys.argv[3])) else 0)

def mostrar(lin):
    for k, v in lin.items(): print(k, "=", v)

if MODO in ("dax_real", "visual_real", "grafico_real"):
    q_ = {"dax_real": lambda: Q_DAX, "visual_real": consulta_visual, "grafico_real": consulta_grafico}[MODO]()
    lin = rodar_dax(q_, int(sys.argv[3]))[0]
    mostrar({k: v for k, v in lin.items() if not k.startswith("[max_") and not k.startswith("[d_")})
    falhas = sum(v for k, v in lin.items() if isinstance(v, (int, float)) and k not in ("[meses]", "[verificacoes]", "[pontos]", "[escala_topo]") and not k.startswith("[max_"))
    sys.exit(1 if falhas else 0)

def varredura(porta):
    """Lê o HTML de todas as medidas 'HTML: ...' em cada mês (e sem filtro) e procura textos quebrados e tags desbalanceadas."""
    import os, re
    tmdl = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Gestão-Financeira.SemanticModel", "definition", "tables", "Medidas.tmdl")
    nomes = re.findall(r"^	measure '(HTML: [^']+)'", open(tmdl, encoding="utf-8").read(), re.M)
    meses = [None] + [f"{MES[m - 1]}/{a}" for a in (2025, 2026) for m in range(1, 13)]
    ruins = [("R$ -", "valor negativo sem o sinal certo"), ("NaN", "NaN"), ("Infinity", "Infinity"), ("width:-", "largura negativa"),
             ("undefined", "undefined"), ("--t:-", "contador negativo"), ("<b></b>", "valor vazio"), ("R$ </", "valor vazio"), ("R$ \"", "valor vazio")]
    falhas = total = 0
    campos = ", ".join(f'"m{i}", [{n}]' for i, n in enumerate(nomes))
    for k in meses:
        q_ = f"EVALUATE ROW({campos})" if k is None else f'EVALUATE CALCULATETABLE(ROW({campos}), TREATAS({{"{k}"}}, dim_calendario[mes_ano]))'
        lin = rodar_dax(q_, porta)[0]
        for i, n in enumerate(nomes):
            h = lin[f"[m{i}]"]
            if h is None: h = ""
            total += 1
            for tag in ("div", "span", "svg", "text", "g"):
                if len(re.findall(f"<{tag}[ >]", h)) != len(re.findall(f"</{tag}>", h)):
                    falhas += 1; print("TAG DESBALANCEADA", k, n, tag); break
            for pad, desc in ruins:
                if pad in h: falhas += 1; print("TEXTO QUEBRADO", k, n, desc)
    print(f"varredura: {total} combinações ({len(nomes)} medidas x {len(meses)} contextos), {falhas} falhas")
    return falhas

if MODO == "varredura":
    sys.exit(1 if varredura(int(sys.argv[3])) else 0)
