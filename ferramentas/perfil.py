import csv, sys, os, collections
D = sys.argv[1]
TABELAS = {
    "dim_calendario.csv": ["data"],
    "dim_conta.csv": ["id_conta"],
    "dim_categoria.csv": ["id_categoria"],
    "dim_meta.csv": ["id_meta"],
    "fato_lancamentos.csv": ["id_lancamento"],
    "fato_orcamento.csv": ["mes_referencia", "id_categoria"],
    "fato_investimentos.csv": ["mes_referencia", "id_conta", "classe_ativo"],
    "fato_aportes_meta.csv": ["data", "id_meta"],
}
ADIT = {
    "fato_lancamentos.csv": ["valor"], "fato_orcamento.csv": ["valor_orcado"],
    "fato_investimentos.csv": ["aporte", "rendimento", "saldo_final"], "fato_aportes_meta.csv": ["valor"],
    "dim_conta.csv": ["saldo_inicial", "limite_credito"], "dim_meta.csv": ["valor_inicial", "valor_alvo", "aporte_mensal_planejado"],
}
for nome, chave in TABELAS.items():
    p = os.path.join(D, nome)
    raw = open(p, "rb").read()
    bom = raw[:3] == b"\xef\xbb\xbf"
    crlf = b"\r\n" in raw
    with open(p, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    cols = list(rows[0].keys())
    nulos = {k: sum(1 for r in rows if r[k] == "") for k in cols}
    nulos = {k: v for k, v in nulos.items() if v}
    ks = collections.Counter(tuple(r[k] for k in chave) for r in rows)
    dup = sum(1 for v in ks.values() if v > 1)
    esp = sum(1 for r in rows for v in r.values() if v != v.strip())
    tot = {k: round(sum(float(r[k]) for r in rows) , 2) for k in ADIT.get(nome, [])}
    print(f"{nome}: linhas={len(rows)} colunas={len(cols)} chave={chave} distintas={len(ks)} repetidas={dup} bom={bom} crlf={crlf} espacos_extras={esp}")
    print(f"   nulos(vazios)={nulos}  totais={tot}")
    dts = [c for c in cols if c in ("data", "data_competencia", "mes_referencia", "data_inicio", "data_alvo", "inicio_mes")]
    for c in dts:
        v = [r[c] for r in rows if r[c]]
        print(f"   {c}: min={min(v)} max={max(v)}")
    for c in ("status", "tipo", "forma_pagamento", "classe_ativo", "periodo_status", "tipo_conta", "natureza", "grupo"):
        if c in cols:
            print(f"   {c}: {dict(collections.Counter(r[c] for r in rows))}")
# FKs
def ids(n, c):
    with open(os.path.join(D, n), encoding="utf-8", newline="") as f:
        return {r[c] for r in csv.DictReader(f)}
cal = ids("dim_calendario.csv", "data")
for tab, col, ref in [("fato_lancamentos.csv","id_conta",ids("dim_conta.csv","id_conta")),
                      ("fato_lancamentos.csv","id_categoria",ids("dim_categoria.csv","id_categoria")),
                      ("fato_lancamentos.csv","data",cal), ("fato_lancamentos.csv","data_competencia",cal),
                      ("fato_orcamento.csv","id_categoria",ids("dim_categoria.csv","id_categoria")),
                      ("fato_orcamento.csv","mes_referencia",cal), ("fato_investimentos.csv","mes_referencia",cal),
                      ("fato_investimentos.csv","id_conta",ids("dim_conta.csv","id_conta")),
                      ("fato_aportes_meta.csv","id_meta",ids("dim_meta.csv","id_meta")), ("fato_aportes_meta.csv","data",cal)]:
    with open(os.path.join(D, tab), encoding="utf-8", newline="") as f:
        orf = sum(1 for r in csv.DictReader(f) if r[col] not in ref)
    print(f"FK {tab}.{col}: orfas={orf}")
# mes_referencia sempre dia 1?
for tab in ("fato_orcamento.csv", "fato_investimentos.csv"):
    with open(os.path.join(D, tab), encoding="utf-8", newline="") as f:
        print(tab, "mes_referencia fora do dia 1:", sum(1 for r in csv.DictReader(f) if not r["mes_referencia"].endswith("-01")))
