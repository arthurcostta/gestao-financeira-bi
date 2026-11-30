#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera a base FICTÍCIA de finanças pessoais (dados sintéticos para demonstração).

- Determinístico: seed fixa, só biblioteca padrão. Rodar duas vezes gera arquivos idênticos.
- Saída: CSVs UTF-8 (vírgula, decimal com ponto, datas ISO AAAA-MM-DD) na mesma pasta do script.
- Persona genérica, sem nomes reais, instituições reais ou dados pessoais.
- "Hoje" da base: 2026-11-28. Lançamentos após essa data são "Previsto" (agendados).
"""
import calendar
import csv
import hashlib
import os
import random
from datetime import date, timedelta

SEED = 2026
HOJE = date(2026, 11, 28)
INICIO = date(2025, 1, 1)
FIM = date(2026, 12, 31)
OUT = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(SEED)

MESES = [(y, m) for y in (2025, 2026) for m in range(1, 13)]
NOMES_MES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho",
             "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
NOMES_MES_CURTO = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
NOMES_DIA = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]

# Feriados nacionais (fixos + móveis) de 2025 e 2026
FERIADOS = {
    date(2025, 1, 1), date(2025, 3, 3), date(2025, 3, 4), date(2025, 4, 18), date(2025, 4, 21),
    date(2025, 5, 1), date(2025, 6, 19), date(2025, 9, 7), date(2025, 10, 12), date(2025, 11, 2),
    date(2025, 11, 15), date(2025, 11, 20), date(2025, 12, 25),
    date(2026, 1, 1), date(2026, 2, 16), date(2026, 2, 17), date(2026, 4, 3), date(2026, 4, 21),
    date(2026, 5, 1), date(2026, 6, 4), date(2026, 9, 7), date(2026, 10, 12), date(2026, 11, 2),
    date(2026, 11, 15), date(2026, 11, 20), date(2026, 12, 25),
}


# ----------------------------------------------------------------- utilidades
def dia_util(d):
    return d.weekday() < 5 and d not in FERIADOS


def ajusta_prox(d):
    while not dia_util(d):
        d += timedelta(days=1)
    return d


def add_months(d, k):
    y = d.year + (d.month - 1 + k) // 12
    m = (d.month - 1 + k) % 12 + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def first(d):
    return date(d.year, d.month, 1)


def c(reais):
    """reais (float) -> centavos (int)"""
    return int(round(reais * 100))


def fmt(cents):
    s = "-" if cents < 0 else ""
    a = abs(cents)
    return f"{s}{a // 100}.{a % 100:02d}"


def inflacao(y, m):
    return 1.004 ** ((y - 2025) * 12 + m - 1)


def pick(opts):
    tot = sum(o[2] for o in opts)
    r = rng.uniform(0, tot)
    acc = 0
    for o in opts:
        acc += o[2]
        if r <= acc:
            return o
    return opts[-1]


def split(total, n):
    w = [rng.uniform(0.5, 1.6) for _ in range(n)]
    s = sum(w)
    parts = [max(100, int(total * x / s)) for x in w]
    parts[-1] = max(100, total - sum(parts[:-1]))
    return parts


def round10(x):
    return int(round(x / 10.0)) * 10


SEAS = {1: 1.05, 2: 0.95, 3: 0.97, 4: 1.0, 5: 1.0, 6: 0.98, 7: 1.05, 8: 0.98, 9: 0.97, 10: 1.02, 11: 1.10, 12: 1.25}
SEAS_ENERGIA = {1: 1.2, 2: 1.25, 3: 1.2, 4: 1.0, 5: 0.9, 6: 0.85, 7: 0.85, 8: 0.9, 9: 0.95, 10: 1.0, 11: 1.1, 12: 1.2}

# ----------------------------------------------------------------- dimensões
CONTAS = [
    # id, nome, tipo, instituicao, saldo_inicial, limite_credito
    (1, "Conta Corrente A", "Conta Corrente", "Banco A", 650.00, 0),
    (2, "Poupança A", "Poupança", "Banco A", 1200.00, 0),
    (3, "Cartão de Crédito A", "Cartão de Crédito", "Banco A", 0.00, 2500),
    (4, "Cartão de Crédito B", "Cartão de Crédito", "Banco B", 0.00, 1200),
    (5, "Carteira", "Dinheiro", "Dinheiro em espécie", 100.00, 0),
    (6, "Investimentos - Renda Fixa", "Investimento", "Corretora C", 1500.00, 0),
    (7, "Investimentos - Renda Variável", "Investimento", "Corretora C", 300.00, 0),
]
CONTA_INICIAL_C = {cid: c(si) for cid, _, _, _, si, _ in CONTAS}

CATS = [
    # categoria, subcategoria, tipo, grupo, natureza
    ("Renda", "Salário líquido", "Receita", "Receita", "Fixa"),
    ("Renda", "13º salário", "Receita", "Receita", "Fixa"),
    ("Renda", "Adicional de férias", "Receita", "Receita", "Variável"),
    ("Renda", "Renda extra", "Receita", "Receita", "Variável"),
    ("Moradia", "Aluguel", "Despesa", "Necessidades", "Fixa"),
    ("Moradia", "Condomínio", "Despesa", "Necessidades", "Fixa"),
    ("Moradia", "Energia elétrica", "Despesa", "Necessidades", "Variável"),
    ("Moradia", "Água", "Despesa", "Necessidades", "Variável"),
    ("Moradia", "Gás de cozinha", "Despesa", "Necessidades", "Variável"),
    ("Comunicação", "Internet", "Despesa", "Necessidades", "Fixa"),
    ("Comunicação", "Celular", "Despesa", "Necessidades", "Fixa"),
    ("Alimentação", "Supermercado", "Despesa", "Necessidades", "Variável"),
    ("Alimentação", "Padaria e feira", "Despesa", "Necessidades", "Variável"),
    ("Alimentação", "Delivery", "Despesa", "Desejos", "Variável"),
    ("Alimentação", "Restaurantes", "Despesa", "Desejos", "Variável"),
    ("Transporte", "Transporte público", "Despesa", "Necessidades", "Variável"),
    ("Transporte", "Aplicativo de transporte", "Despesa", "Desejos", "Variável"),
    ("Saúde", "Farmácia", "Despesa", "Necessidades", "Variável"),
    ("Saúde", "Consultas e exames", "Despesa", "Necessidades", "Variável"),
    ("Saúde", "Academia", "Despesa", "Desejos", "Fixa"),
    ("Educação", "Curso online", "Despesa", "Necessidades", "Fixa"),
    ("Lazer", "Streaming de vídeo", "Despesa", "Desejos", "Fixa"),
    ("Lazer", "Streaming de música", "Despesa", "Desejos", "Fixa"),
    ("Lazer", "Cinema e eventos", "Despesa", "Desejos", "Variável"),
    ("Lazer", "Hobbies e jogos", "Despesa", "Desejos", "Variável"),
    ("Cuidados pessoais", "Salão e barbearia", "Despesa", "Necessidades", "Variável"),
    ("Vestuário", "Roupas e calçados", "Despesa", "Desejos", "Variável"),
    ("Presentes", "Presentes e doações", "Despesa", "Desejos", "Variável"),
    ("Viagem", "Viagem", "Despesa", "Desejos", "Variável"),
    ("Compras parceladas", "Eletrônicos e utensílios", "Despesa", "Desejos", "Variável"),
    ("Transferências", "Pagamento de fatura", "Transferência", "Neutro", "Fixa"),
    ("Transferências", "Transferência para poupança", "Transferência", "Poupança", "Fixa"),
    ("Transferências", "Aporte em investimentos", "Transferência", "Poupança", "Fixa"),
    ("Transferências", "Saque para carteira", "Transferência", "Neutro", "Variável"),
]
CID = {sub: i + 1 for i, (_, sub, _, _, _) in enumerate(CATS)}
CAT_TIPO = {i + 1: t for i, (_, _, t, _, _) in enumerate(CATS)}

METAS = [
    # id, nome, valor_inicial, valor_alvo, data_inicio, data_alvo, id_conta_destino, aporte_mensal
    (1, "Reserva de emergência", 1500.00, 10000.00, date(2025, 1, 1), date(2027, 12, 31), 6, 200.00),
    (2, "Viagem de férias", 600.00, 3500.00, date(2025, 1, 1), date(2027, 12, 31), 2, 80.00),
    (3, "Notebook novo", 600.00, 3000.00, date(2025, 1, 1), date(2027, 9, 30), 2, 70.00),
    (4, "Curso de especialização", 0.00, 1600.00, date(2025, 4, 1), date(2028, 6, 30), 2, 40.00),
]
APORTE_VARIAVEL = 50.00  # mensal, a partir de jul/2025, conta 7

# Valores contratuais (2025, 2026) - fonte única para lançamentos e orçamento
FIXOS = {
    "Aluguel": (1100.00, 1180.00),
    "Condomínio": (250.00, 265.00),
    "Internet": (100.00, 105.00),
    "Celular": (55.00, 58.00),
    "Academia": (90.00, 95.00),
    "Curso online": (80.00, 80.00),
    "Streaming de vídeo": (40.00, 44.00),
    "Streaming de música": (21.90, 23.90),
}

# ----------------------------------------------------------------- lançamentos
lancs = []
_seq = [0]
_tr = [0]


def add(data, conta, sub, desc, valor_c, forma, comp=None, pa=None, pt=None, idp=None, idt=None):
    if data < INICIO or data > FIM:
        return
    _seq[0] += 1
    lancs.append({
        "seq": _seq[0], "data": data, "comp": comp if comp else first(data), "conta": conta,
        "cat": CID[sub], "desc": desc, "valor": valor_c, "forma": forma,
        "pa": pa, "pt": pt, "idp": idp, "idt": idt,
    })


def transfer(data, origem, destino, sub, desc, valor_c, forma="Transferência"):
    if data < INICIO or data > FIM:
        return None
    _tr[0] += 1
    idt = f"TR-{_tr[0]:04d}"
    add(data, origem, sub, desc, -valor_c, forma, idt=idt)
    add(data, destino, sub, desc, valor_c, forma, idt=idt)
    return idt


# Especificação de gastos variáveis recorrentes
VAR = [
    dict(sub="Supermercado", base=720, n=(4, 6), adj=0.97,
         pay=[("Cartão de Crédito", 3, 55), ("Débito", 1, 45)],
         desc=["Supermercado Bairro", "SUPERMERC BAIRRO", "Mercado Central", "Hipermercado Centro"]),
    dict(sub="Padaria e feira", base=120, n=(5, 8), adj=1.0,
         pay=[("Dinheiro", 5, 100)],
         desc=["Padaria", "Feira livre", "Hortifruti"]),
    dict(sub="Delivery", base=190, n=(3, 6), adj=0.95,
         pay=[("Cartão de Crédito", 3, 60), ("PIX", 1, 40)],
         desc=["Delivery App - Pedido", "DELIVERY APP*PEDIDO", "Delivery de comida"]),
    dict(sub="Restaurantes", base=95, n=(1, 3), adj=0.95,
         pay=[("Cartão de Crédito", 3, 50), ("Débito", 1, 50)],
         desc=["Restaurante", "Lanchonete", "Pizzaria"]),
    dict(sub="Aplicativo de transporte", base=70, n=(3, 6), adj=0.95,
         pay=[("Cartão de Crédito", 3, 100)],
         desc=["App de transporte - corrida", "CORRIDA APP TRANSP"]),
    dict(sub="Transporte público", base=180, n=(2, 2), adj=1.0,
         pay=[("Débito", 1, 100)],
         desc=["Recarga cartão de transporte"]),
    dict(sub="Farmácia", base=60, n=(1, 2), adj=0.95,
         pay=[("Débito", 1, 50), ("Cartão de Crédito", 3, 50)],
         desc=["Farmácia"]),
    dict(sub="Cinema e eventos", base=80, n=(1, 2), adj=0.95,
         pay=[("Cartão de Crédito", 3, 70), ("PIX", 1, 30)],
         desc=["Cinema", "Ingresso de evento", "Show / teatro"]),
    dict(sub="Hobbies e jogos", base=45, n=(1, 2), adj=0.95,
         pay=[("Cartão de Crédito", 4, 60), ("Cartão de Crédito", 3, 40)],
         desc=["Jogo digital", "Material de hobby", "Livro"]),
    dict(sub="Salão e barbearia", base=60, n=(1, 2), adj=1.0,
         pay=[("PIX", 1, 70), ("Dinheiro", 5, 30)],
         desc=["Salão de beleza", "Barbearia"]),
]

PARCELAMENTOS = [
    # id, data, descricao, subcategoria, total, n, conta(cartão)
    ("PC-001", date(2025, 3, 12), "Fone de ouvido", "Eletrônicos e utensílios", 240.00, 4, 3),
    ("PC-002", date(2025, 6, 20), "Tênis esportivo", "Roupas e calçados", 300.00, 5, 3),
    ("PC-003", date(2025, 9, 10), "Liquidificador", "Eletrônicos e utensílios", 360.00, 6, 4),
    ("PC-004", date(2025, 11, 24), "Monitor (Black Friday)", "Eletrônicos e utensílios", 600.00, 10, 4),
    ("PC-005", date(2026, 3, 8), "Cadeira de escritório", "Eletrônicos e utensílios", 360.00, 6, 3),
    ("PC-006", date(2026, 8, 15), "Tablet", "Eletrônicos e utensílios", 600.00, 10, 3),
]

ESTORNOS = [
    (date(2025, 4, 17), "Delivery", "Estorno - pedido cancelado (Delivery App)", 38.90, "Cartão de Crédito", 3),
    (date(2025, 8, 5), "Roupas e calçados", "Estorno - devolução de compra", 79.90, "Cartão de Crédito", 3),
    (date(2025, 10, 22), "Aplicativo de transporte", "Estorno - corrida cobrada em duplicidade", 14.50, "Cartão de Crédito", 3),
    (date(2026, 2, 11), "Supermercado", "Estorno - item cobrado em duplicidade", 22.30, "Cartão de Crédito", 3),
    (date(2026, 5, 9), "Farmácia", "Reembolso de compra", 45.00, "PIX", 1),
    (date(2026, 9, 19), "Cinema e eventos", "Estorno - evento cancelado", 60.00, "Cartão de Crédito", 3),
]


def gerar_receitas(y, m):
    # Salário líquido (fixo R$ 4.000)
    add(ajusta_prox(date(y, m, 5)), 1, "Salário líquido", "Salário - Empregador", c(4000.00), "Transferência")
    # Renda extra ocasional (0 a 400), só em meses já realizados
    if date(y, m, 1) <= HOJE and rng.random() < 0.35:
        dia = rng.randint(10, 25)
        d = date(y, m, dia)
        if d <= HOJE:
            add(d, 1, "Renda extra", "Projeto avulso (renda extra)", c(rng.choice(range(100, 401, 20))), "PIX")


def gerar_fixos(y, m):
    j = 0 if y == 2025 else 1
    infl = inflacao(y, m)
    # competência das contas de consumo = mês anterior (limitada ao início da base)
    ant = max(add_months(date(y, m, 1), -1), INICIO)

    def fx(sub):
        return c(FIXOS[sub][j])

    add(ajusta_prox(date(y, m, 8)), 1, "Aluguel", "Aluguel do apartamento", -fx("Aluguel"), "Boleto")
    add(ajusta_prox(date(y, m, 10)), 1, "Condomínio", "Taxa de condomínio", -fx("Condomínio"), "Boleto")
    add(ajusta_prox(date(y, m, 15)), 1, "Energia elétrica", "Conta de energia",
        -c(95 * SEAS_ENERGIA[m] * infl * rng.uniform(0.85, 1.15)), "Boleto", comp=ant)
    add(ajusta_prox(date(y, m, 18)), 1, "Água", "Conta de água",
        -c(58 * infl * rng.uniform(0.85, 1.15)), "Boleto", comp=ant)
    add(ajusta_prox(date(y, m, 12)), 1, "Internet", "Internet residencial", -fx("Internet"), "Débito automático")
    add(date(y, m, 20), 3, "Celular", "Plano de celular", -fx("Celular"), "Cartão de Crédito")
    if m in (2, 5, 8, 11):
        add(date(y, m, 22), 1, "Gás de cozinha", "Botijão de gás", -c(105 * infl), "PIX")
    add(date(y, m, 7), 3, "Academia", "Mensalidade da academia", -fx("Academia"), "Cartão de Crédito")
    add(date(y, m, 3), 4, "Curso online", "Assinatura de curso online", -fx("Curso online"), "Cartão de Crédito")
    add(date(y, m, 15), 4, "Streaming de vídeo", "Assinatura streaming de vídeo",
        -fx("Streaming de vídeo"), "Cartão de Crédito")
    add(date(y, m, 22), 4, "Streaming de música", "Assinatura streaming de música",
        -fx("Streaming de música"), "Cartão de Crédito")


def gerar_variaveis(y, m):
    dim = calendar.monthrange(y, m)[1]
    if date(y, m, 1) > HOJE:
        return
    last = dim if date(y, m, dim) <= HOJE else HOJE.day
    frac = last / dim
    infl = inflacao(y, m)
    for s in VAR:
        n = rng.randint(*s["n"])
        if frac < 1:
            n = max(1, round(n * frac))
        total = s["base"] * SEAS[m] * infl * rng.gauss(1, 0.07) * frac
        for amt in split(c(total), n):
            forma, conta, _ = pick(s["pay"])
            mind = 2 if forma == "Dinheiro" else 1
            add(date(y, m, rng.randint(mind, last)), conta, s["sub"], rng.choice(s["desc"]), -amt, forma)

    # Gastos ocasionais
    # Consultas e exames
    if rng.random() < 0.30:
        forma, conta, _ = pick([("PIX", 1, 50), ("Débito", 1, 50)])
        add(date(y, m, rng.randint(1, last)), conta, "Consultas e exames",
            rng.choice(["Consulta médica", "Exames laboratoriais", "Consulta odontológica"]),
            -c(rng.uniform(80, 250)), forma)
    # Roupas e calçados
    p_rou = {11: 0.9, 12: 0.9, 7: 0.7}.get(m, 0.4)
    if rng.random() < p_rou:
        lo, hi = (100, 230) if m in (11, 12) else (60, 160)
        forma, conta, _ = pick([("Cartão de Crédito", 3, 60), ("Cartão de Crédito", 4, 40)])
        d = "Compra Black Friday - roupas" if m == 11 else rng.choice(["Camiseta e calça", "Calçado", "Roupas"])
        add(date(y, m, rng.randint(1, last)), conta, "Roupas e calçados", d, -c(rng.uniform(lo, hi)), forma)
    # Presentes e doações
    p_pre = {12: 1.0, 5: 0.8, 8: 0.8}.get(m, 0.25)
    if rng.random() < p_pre:
        lo, hi = (100, 200) if m == 12 else (30, 80)
        forma, conta, _ = pick([("Cartão de Crédito", 3, 50), ("PIX", 1, 50)])
        add(date(y, m, rng.randint(1, last)), conta, "Presentes e doações",
            rng.choice(["Presente de aniversário", "Presente", "Doação"]), -c(rng.uniform(lo, hi)), forma)


def gerar_viagem():
    add(date(2026, 1, 10), 1, "Viagem", "Passagem de ônibus - ida e volta", -c(220.00), "PIX")
    add(date(2026, 1, 16), 3, "Viagem", "Hospedagem (2 diárias)", -c(280.00), "Cartão de Crédito")
    add(date(2026, 1, 17), 3, "Viagem", "Alimentação na viagem", -c(62.40), "Cartão de Crédito")
    add(date(2026, 1, 18), 5, "Viagem", "Passeio turístico", -c(45.00), "Dinheiro")
    add(date(2026, 1, 19), 3, "Viagem", "Alimentação na viagem", -c(88.10), "Cartão de Crédito")


def gerar_parcelas():
    for idp, d0, desc, sub, total, n, conta in PARCELAMENTOS:
        tot_c = c(total)
        base = tot_c // n
        for k in range(1, n + 1):
            valor = base if k < n else tot_c - base * (n - 1)
            d = add_months(d0, k - 1)
            add(d, conta, sub, f"{desc} ({k}/{n})", -valor, "Cartão de Crédito", pa=k, pt=n, idp=idp)


def gerar_estornos():
    for d, sub, desc, v, forma, conta in ESTORNOS:
        add(d, conta, sub, desc, c(v), forma)


def gerar_extras_renda():
    # 13º salário em duas parcelas (líquido aproximado) e adicional de férias
    for d in (date(2025, 11, 28), date(2025, 12, 19), date(2026, 11, 27), date(2026, 12, 18)):
        add(d, 1, "13º salário", "13º salário - parcela", c(2000.00), "Transferência")
    add(date(2026, 7, 3), 1, "Adicional de férias", "Adicional de férias (1/3)", c(1100.00), "Transferência")


def gerar_aportes(y, m):
    d = date(y, m, 6)
    out = []
    for mid, nome, _vi, _va, dini, _dalvo, conta_dest, aporte in METAS:
        if d < dini:
            continue
        sub = "Aporte em investimentos" if conta_dest == 6 else "Transferência para poupança"
        idt = transfer(d, 1, conta_dest, sub, f"Aporte - Meta: {nome}", c(aporte))
        out.append((d, mid, c(aporte), idt))
    if d >= date(2025, 7, 1):
        transfer(d, 1, 7, "Aporte em investimentos", "Aporte - Renda variável", c(APORTE_VARIAVEL))
    return out


def gerar_saque(y, m):
    if date(y, m, 1) > HOJE:
        return
    ini, fim = date(y, m, 1), date(y, m, calendar.monthrange(y, m)[1])
    gasto = -sum(l["valor"] for l in lancs if l["conta"] == 5 and ini <= l["data"] <= fim and l["valor"] < 0)
    if gasto > 0:
        valor = -(-gasto // 1000) * 1000  # arredonda para cima em R$ 10
        transfer(date(y, m, 1), 1, 5, "Saque para carteira", "Saque em espécie", valor)


def gerar_faturas():
    totais = {}
    for l in lancs:
        if l["conta"] in (3, 4) and l["cat"] != CID["Pagamento de fatura"]:
            k = (l["conta"], l["data"].year, l["data"].month)
            totais[k] = totais.get(k, 0) + l["valor"]
    for (conta, y, m), tot in sorted(totais.items()):
        if tot >= 0:
            continue
        dia = 10 if conta == 3 else 12
        venc = ajusta_prox(date(add_months(date(y, m, 1), 1).year, add_months(date(y, m, 1), 1).month, dia))
        nome = "Cartão A" if conta == 3 else "Cartão B"
        if venc <= FIM:
            transfer(venc, 1, conta, "Pagamento de fatura", f"Pagamento de fatura {nome} ({m:02d}/{y})",
                     -tot, forma="Boleto")


# ----------------------------------------------------------------- orçamento
def orcamento(sub, y, m, parcelas_mes):
    j = 0 if y == 2025 else 1
    infl = inflacao(y, m)
    if sub in FIXOS:
        return c(FIXOS[sub][j])
    if sub == "Energia elétrica":
        return c(round10(100 * SEAS_ENERGIA[m] * infl))
    if sub == "Água":
        return c(60)
    if sub == "Gás de cozinha":
        return c(35)
    for s in VAR:
        if s["sub"] == sub:
            return c(round10(s["base"] * s["adj"] * SEAS[m] * infl))
    if sub == "Consultas e exames":
        return c(40)
    if sub == "Roupas e calçados":
        return c(160 if m in (11, 12) else 80)
    if sub == "Presentes e doações":
        return c(150 if m == 12 else (60 if m in (5, 8) else 40))
    if sub == "Viagem":
        return c(650) if (y, m) == (2026, 1) else 0
    if sub == "Eletrônicos e utensílios":
        return parcelas_mes
    return 0


# ----------------------------------------------------------------- execução
def main():
    aportes_meta = []
    for y, m in MESES:
        gerar_receitas(y, m)
        gerar_fixos(y, m)
        gerar_variaveis(y, m)
        aportes_meta += gerar_aportes(y, m)
    gerar_viagem()
    gerar_parcelas()
    gerar_estornos()
    gerar_extras_renda()
    for y, m in MESES:
        gerar_saque(y, m)
    gerar_faturas()

    lancs.sort(key=lambda l: (l["data"], l["seq"]))
    for i, l in enumerate(lancs, 1):
        l["id"] = i

    arquivos = {}

    def escrever(nome, cab, linhas):
        caminho = os.path.join(OUT, nome)
        with open(caminho, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(cab)
            w.writerows(linhas)
        arquivos[nome] = caminho

    # dim_calendario
    cal = []
    d = INICIO
    while d <= FIM:
        fim_mes = 1 if d.day == calendar.monthrange(d.year, d.month)[1] else 0
        cal.append([
            d.isoformat(), d.year, (d.month - 1) // 3 + 1, f"T{(d.month - 1) // 3 + 1}", d.month,
            NOMES_MES[d.month - 1], NOMES_MES_CURTO[d.month - 1], f"{d.year}-{d.month:02d}",
            d.year * 100 + d.month, first(d).isoformat(), d.day, NOMES_DIA[d.weekday()], d.weekday() + 1,
            1 if dia_util(d) else 0, fim_mes, "Realizado" if d <= HOJE else "Futuro",
        ])
        d += timedelta(days=1)
    escrever("dim_calendario.csv",
             ["data", "ano", "trimestre", "trimestre_nome", "mes", "nome_mes", "nome_mes_curto", "ano_mes",
              "ano_mes_ordem", "inicio_mes", "dia", "dia_semana", "dia_semana_num", "dia_util", "fim_de_mes",
              "periodo_status"], cal)

    escrever("dim_conta.csv",
             ["id_conta", "nome_conta", "tipo_conta", "instituicao", "saldo_inicial", "limite_credito"],
             [[a, b, t, i, f"{si:.2f}", f"{lim:.2f}"] for a, b, t, i, si, lim in CONTAS])

    escrever("dim_categoria.csv",
             ["id_categoria", "categoria", "subcategoria", "tipo", "grupo", "natureza"],
             [[i + 1, a, b, t, g, n] for i, (a, b, t, g, n) in enumerate(CATS)])

    escrever("dim_meta.csv",
             ["id_meta", "nome_meta", "valor_inicial", "valor_alvo", "data_inicio", "data_alvo",
              "id_conta_destino", "aporte_mensal_planejado"],
             [[a, b, f"{vi:.2f}", f"{va:.2f}", di.isoformat(), da.isoformat(), cd, f"{ap:.2f}"]
              for a, b, vi, va, di, da, cd, ap in METAS])

    escrever("fato_lancamentos.csv",
             ["id_lancamento", "data", "data_competencia", "id_conta", "id_categoria", "descricao", "valor",
              "forma_pagamento", "status", "parcela_atual", "parcelas_total", "id_parcelamento", "id_transferencia"],
             [[l["id"], l["data"].isoformat(), l["comp"].isoformat(), l["conta"], l["cat"], l["desc"],
               fmt(l["valor"]), l["forma"], "Realizado" if l["data"] <= HOJE else "Previsto",
               l["pa"] if l["pa"] else "", l["pt"] if l["pt"] else "", l["idp"] or "", l["idt"] or ""]
              for l in lancs])

    # fato_aportes_meta
    escrever("fato_aportes_meta.csv",
             ["data", "id_meta", "valor", "status", "id_transferencia"],
             [[d.isoformat(), mid, fmt(v), "Realizado" if d <= HOJE else "Previsto", idt or ""]
              for d, mid, v, idt in sorted(aportes_meta)])

    # fato_orcamento
    parc_mes = {}
    for l in lancs:
        if l["pt"]:
            k = (l["data"].year, l["data"].month)
            parc_mes[k] = parc_mes.get(k, 0) + (-l["valor"])
    orc = []
    for y, m in MESES:
        for i, (_cat, sub, tipo, _g, _n) in enumerate(CATS):
            if tipo != "Despesa":
                continue
            v = orcamento(sub, y, m, parc_mes.get((y, m), 0))
            if v > 0:
                orc.append([date(y, m, 1).isoformat(), i + 1, fmt(v)])
    escrever("fato_orcamento.csv", ["mes_referencia", "id_categoria", "valor_orcado"], orc)

    # fato_investimentos (apenas meses realizados: jan/2025 a nov/2026)
    saldo = {("Renda fixa", 6): c(1500.00), ("Ações", 7): c(200.00), ("FIIs", 7): c(100.00)}
    inv = []
    for y, m in MESES:
        if date(y, m, 1) > HOJE:
            continue
        ref = date(y, m, 1)
        aporte = {k: 0 for k in saldo}
        aporte[("Renda fixa", 6)] = c(METAS[0][7])
        if ref >= date(2025, 7, 1):
            if ref >= date(2026, 3, 1):
                aporte[("Ações", 7)] = c(20.00)
                aporte[("FIIs", 7)] = c(20.00)
                aporte[("Cripto", 7)] = c(10.00)
                saldo.setdefault(("Cripto", 7), 0)
            else:
                aporte[("Ações", 7)] = c(25.00)
                aporte[("FIIs", 7)] = c(25.00)
        for k in list(saldo.keys()):
            classe, conta = k
            taxa = {"Renda fixa": rng.gauss(0.0085, 0.0008),
                    "Ações": rng.gauss(0.005, 0.045),
                    "FIIs": rng.gauss(0.007, 0.015),
                    "Cripto": max(-0.35, rng.gauss(0.01, 0.12))}[classe]
            ap = aporte.get(k, 0)
            ini = saldo[k]
            rend = int(round((ini + ap / 2.0) * taxa))
            fin = ini + ap + rend
            inv.append([ref.isoformat(), conta, classe, fmt(ini), fmt(ap), fmt(rend), fmt(fin)])
            saldo[k] = fin
    escrever("fato_investimentos.csv",
             ["mes_referencia", "id_conta", "classe_ativo", "saldo_inicial", "aporte", "rendimento", "saldo_final"],
             inv)

    print(f"Lançamentos: {len(lancs)}")
    for nome in sorted(arquivos):
        with open(arquivos[nome], "rb") as f:
            h = hashlib.sha256(f.read()).hexdigest()[:16]
        print(f"{nome:28s} sha256={h}")


if __name__ == "__main__":
    main()
