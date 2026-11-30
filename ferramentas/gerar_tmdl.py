#!/usr/bin/env python3
# Gera expressions.tmdl e tables/*.tmdl (Power Query M + colunas) a partir de uma especificação.
import os, sys
MODELO = sys.argv[1]      # pasta .../Gestão-Financeira.SemanticModel/definition
PASTA_DADOS = sys.argv[2].rstrip('"').rstrip("\\") + "\\"  # caminho absoluto da pasta dados, sempre com \ no final

T = "\t"
# tipo: (dataType TMDL, tipo M, formatString, summarizeBy)
TIPOS = {
    "int":  ("int64",    "Int64.Type",    "0",          "none"),
    "txt":  ("string",   "type text",     None,         "none"),
    "date": ("dateTime", "type date",     "dd/mm/yyyy", "none"),
    "cur":  ("decimal",  "Currency.Type", "#,0.00",     "none"),
}
TABELAS = {
    "dim_calendario": ("dim_calendario.csv", [], [
        ("data","date"),("ano","int"),("trimestre","int"),("trimestre_nome","txt"),("mes","int"),("nome_mes","txt"),
        ("nome_mes_curto","txt"),("ano_mes","txt"),("ano_mes_ordem","int"),("inicio_mes","date"),("dia","int"),
        ("dia_semana","txt"),("dia_semana_num","int"),("dia_util","int"),("fim_de_mes","int"),("periodo_status","txt")]),
    "dim_conta": ("dim_conta.csv", [], [
        ("id_conta","int"),("nome_conta","txt"),("tipo_conta","txt"),("instituicao","txt"),("saldo_inicial","cur"),("limite_credito","cur")]),
    "dim_categoria": ("dim_categoria.csv", [], [
        ("id_categoria","int"),("categoria","txt"),("subcategoria","txt"),("tipo","txt"),("grupo","txt"),("natureza","txt")]),
    "dim_meta": ("dim_meta.csv", [], [
        ("id_meta","int"),("nome_meta","txt"),("valor_inicial","cur"),("valor_alvo","cur"),("data_inicio","date"),("data_alvo","date"),
        ("id_conta_destino","int"),("aporte_mensal_planejado","cur")]),
    "fato_lancamentos": ("fato_lancamentos.csv", ["parcela_atual","parcelas_total","id_parcelamento","id_transferencia"], [
        ("id_lancamento","int"),("data","date"),("data_competencia","date"),("id_conta","int"),("id_categoria","int"),("descricao","txt"),
        ("valor","cur"),("forma_pagamento","txt"),("status","txt"),("parcela_atual","int"),("parcelas_total","int"),
        ("id_parcelamento","txt"),("id_transferencia","txt")]),
    "fato_orcamento": ("fato_orcamento.csv", [], [("mes_referencia","date"),("id_categoria","int"),("valor_orcado","cur")]),
    "fato_investimentos": ("fato_investimentos.csv", [], [
        ("mes_referencia","date"),("id_conta","int"),("classe_ativo","txt"),("saldo_inicial","cur"),("aporte","cur"),("rendimento","cur"),("saldo_final","cur")]),
    "fato_aportes_meta": ("fato_aportes_meta.csv", ["id_transferencia"], [
        ("data","date"),("id_meta","int"),("valor","cur"),("status","txt"),("id_transferencia","txt")]),
}

def m_tabela(arquivo, vazios, cols):
    tip = ", ".join(f'{{"{n}", {TIPOS[t][1]}}}' for n, t in cols)
    L = ["let", f'    Fonte = fnLerCsv("{arquivo}"),']
    prev = "Fonte"
    if vazios:
        lst = ", ".join(f'"{c}"' for c in vazios)
        L.append(f'    SemVazios = Table.ReplaceValue({prev}, "", null, Replacer.ReplaceValue, {{{lst}}}),')
        prev = "SemVazios"
    L.append(f'    Tipado = Table.TransformColumnTypes({prev}, {{{tip}}}, "en-US")')
    L += ["in", "    Tipado"]
    return L

def tabela_tmdl(nome, arquivo, vazios, cols):
    out = [f"table {nome}", ""]
    for n, t in cols:
        dt, _, fmt, summ = TIPOS[t]
        out.append(f"{T}column {n}")
        out.append(f"{T}{T}dataType: {dt}")
        if fmt: out.append(f"{T}{T}formatString: {fmt}")
        out.append(f"{T}{T}summarizeBy: {summ}")
        out.append(f"{T}{T}sourceColumn: {n}")
        out.append("")
    out.append(f"{T}partition {nome} = m")
    out.append(f"{T}{T}mode: import")
    out.append(f"{T}{T}source =")
    for ln in m_tabela(arquivo, vazios, cols):
        out.append(f"{T*4}{ln}")
    out.append("")
    return "\n".join(out)

os.makedirs(os.path.join(MODELO, "tables"), exist_ok=True)
for nome, (arq, vz, cols) in TABELAS.items():
    with open(os.path.join(MODELO, "tables", f"{nome}.tmdl"), "w", encoding="utf-8", newline="\n") as f:
        f.write(tabela_tmdl(nome, arq, vz, cols))

fn = [
    "(arquivo as text) as table =>",
    "let",
    '    Pasta = Text.TrimEnd(PastaDados, "\\") & "\\",',
    '    Bruto = Csv.Document(File.Contents(Pasta & arquivo), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
    "    ComCabecalho = Table.PromoteHeaders(Bruto, [PromoteAllScalars = true])",
    "in",
    "    ComCabecalho",
]
exp = [f'expression PastaDados = "{PASTA_DADOS}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
       f"{T}annotation PBI_ResultType = Text", "",
       "expression fnLerCsv ="]
exp += [f"{T*2}{ln}" for ln in fn]
exp += [f"{T}annotation PBI_ResultType = Function", ""]
with open(os.path.join(MODELO, "expressions.tmdl"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(exp))
print("ok", len(TABELAS), "tabelas")
