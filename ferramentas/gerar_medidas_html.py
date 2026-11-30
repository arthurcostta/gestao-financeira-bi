#!/usr/bin/env python3
# Reescreve/gera as medidas "HTML: ..." (cards animados) em Medidas.tmdl. Rodar com o Desktop FECHADO.
import re, sys, uuid
from tokens import DEFS

TMDL = sys.argv[1]
PASTA = "8 Visuais HTML"
M = {}                      # nome -> expressão DAX (multilinha)

def f1(x): return f'FORMAT({x}, "0.0", "en-US")'
def f0(x): return f'FORMAT({x}, "0", "en-US")'

def ring(p, grad, cls, t=None, centro=None, vazio=None):
    """Anel animado. p: expressão DAX 0..100 (arco). grad/cls: expressões DAX de texto (ex.: "gG").
    t: valor da contagem no centro (default = p). centro: expressão DAX de texto que substitui a contagem."""
    t = t or p
    cen = centro if centro else f'"<span class=\'cnt\' style=\'--t:" & {f0(t)} & "\'></span>"'
    if vazio and not centro: cen = f'IF({vazio}, "–", {cen})'
    return ("\"<div class='rw'><svg viewBox='0 0 110 110'>" + DEFS +
            "<circle class='rt' cx='55' cy='55' r='46'/>"
            "<circle class='rf \" & " + cls + " & \"' cx='55' cy='55' r='46' pathLength='100' stroke='url(#\" & " + grad + " & \")' "
            "style='stroke-dasharray:\" & " + f1(p) + " & \" 100\" & IF(" + p + " <= 0, \";opacity:0\", \"\") & \"'/></svg>"
            "<div class='rc'>\" & " + cen + " & \"</div></div>\"")

# ------------------------------------------------------------ pop-ups ao passar o mouse (CSS puro)
# kd: painel de detalhe que cobre o cartão (abre ao passar o mouse no cartão ou numa legenda t1..t4)
# rb: balão que abre sob/sobre uma linha de lista
def q(t): return '"' + t + '"'
def brl(x): return f'"R$ " & FORMAT({x}, "#,0.00")'
def brl_sinal(x): return f'IF({x} < 0, "−R$ " & FORMAT(-({x}), "#,0.00"), "R$ " & FORMAT({x}, "#,0.00"))'

def lista(origem, col, med, n=4, rotulo=None, fmt=None):
    """DAX de texto: as n maiores linhas de `origem` (tabela com a coluna `col`) segundo `med`, como <div class='kr'>nome valor</div>."""
    rot = rotulo or col
    val = fmt or brl_sinal(med)
    t = f'TOPN({n}, FILTER({origem}, NOT ISBLANK({med})), {med}, DESC)'
    return f'CONCATENATEX({t}, "<div class=\'kr\'><span>" & {rot} & "</span><b>" & {val} & "</b></div>", "", {med}, DESC)'

def linha(nome, valor_dax, cls=None, cls_dax=None):
    """Uma linha fixa nome/valor do pop-up. nome: texto literal; valor_dax: expressão DAX de texto; cls: classe literal ou cls_dax: expressão DAX."""
    if cls_dax: c = f" class=\'\" & {cls_dax} & \"\'"
    elif cls: c = f" class=\'{cls}\'"
    else: c = ""
    return f'"<div class=\'kr\'><span>{nome}</span><b{c}>" & {valor_dax} & "</b></div>"'

def nada(texto): return f'"<div class=\'kr\'><span>{texto}</span></div>"'

def so_com(cond, expr): return f'IF({cond}, "", {expr})'
SUBCAT, CAT = "dim_categoria[subcategoria]", "dim_categoria[categoria]"
def subcats(filtro=None):
    return f'CALCULATETABLE(VALUES({SUBCAT}), {filtro})' if filtro else f'VALUES({SUBCAT})'

def pop(tipo, titulo, corpo, nota=None, cls=""):
    """DAX de texto do pop-up. tipo: kd|rb. titulo/corpo/nota: expressões DAX de texto."""
    n = f' & "<div class=\'kd-f\'>" & {nota} & "</div>"' if nota else ""
    c = f"{tipo} {cls}".strip()
    return f'"<div class=\'{c}\'><div class=\'kd-t\'>" & {titulo} & "</div>" & {corpo}{n} & "</div>"'
def kd(titulo, corpo, nota=None, cls=""): return pop("kd", titulo, corpo, nota, cls)
def rb(titulo, corpo, nota=None): return pop("rb", titulo, corpo, nota)

def kpi(nome, rotulo, classe_val, valor_dax, p, grad, cls, sub_dax, pre="", vazio="ISBLANK(v)", detalhe=None):
    """Cartão com anel à esquerda e número à direita. detalhe: DAX de texto do pop-up (kd), aberto ao passar o mouse no cartão."""
    det = f' & {detalhe}' if detalhe else ''
    return (pre + "RETURN \"<div class='card kp hk'>\" & " + ring(p, grad, cls, vazio=vazio) +
            " & \"<div class='kt'><div class='lbl'>" + rotulo + "</div><div class='val " + classe_val + "'>\" & " + valor_dax +
            " & \"</div><div class='sub'>\" & " + sub_dax + " & \"</div></div></div>\"" + det)

# ------------------------------------------------------------ KPIs página 1 (com pop-up de detalhe ao passar o mouse)
M["HTML: Quanto entrou"] = (
    'VAR v = [Quanto entrou]\n'
    'VAR p = IF(ISBLANK(v), 0, 100)\n' +
    kpi("", "Quanto entrou", "pos", 'IF(ISBLANK(v), "–", "R$ " & FORMAT(v, "#,0.00"))', "p", '"gG"', '"g"', '"Salário, 13º e outras entradas"',
        detalhe=so_com("ISBLANK(v)", kd(q("De onde veio o dinheiro"), lista(subcats(), SUBCAT, "[Quanto entrou]", 4)))))

M["HTML: Quanto saiu"] = (
    'VAR v = [Quanto saiu]\n'
    'VAR e = [Quanto entrou]\n'
    'VAR p = IF(ISBLANK(v) || ISBLANK(e) || e = 0, 0, MIN(v / e, 1) * 100)\n' +
    kpi("", "Quanto saiu", "neg", 'IF(ISBLANK(v), "–", "R$ " & FORMAT(v, "#,0.00"))', "p", '"gP"', '"p"',
        'IF(ISBLANK(e) || e = 0, "Tudo o que foi gasto, no cartão ou não", "do que entrou foi gasto")', vazio="ISBLANK(v) || ISBLANK(e) || e = 0",
        detalhe=so_com("ISBLANK(v)", kd(q("Onde você mais gastou"), lista(subcats(), SUBCAT, "[Quanto saiu]", 4)))))

M["HTML: Quanto sobrou"] = (
    'VAR v = [Quanto sobrou]\n'
    'VAR e = [Quanto entrou]\n'
    'VAR p = IF(ISBLANK(v) || ISBLANK(e) || e = 0, 0, MAX(MIN(v / e, 1), 0) * 100)\n'
    'VAR neg = NOT ISBLANK(v) && v < 0\n'
    'VAR txt = IF(ISBLANK(v), "–", IF(v < 0, "−R$ " & FORMAT(-v, "#,0.00"), "R$ " & FORMAT(v, "#,0.00")))\n'
    'VAR cls = IF(ISBLANK(v), "neu", IF(v < 0, "neg", "acc"))\n'
    'VAR sub = IF(ISBLANK(v), "Sem movimento no período", IF(v < 0, "Faltou: saiu mais do que entrou", "do que entrou ficou sobrando"))\n'
    'VAR ent = COALESCE(e, 0)\n'
    'VAR sai = COALESCE([Quanto saiu], 0)\n' +
    kpi("", "Quanto sobrou", '" & cls & "', "txt", "p", 'IF(neg, "gP", "gC")', 'IF(neg, "p", "c")', "sub",
        detalhe=so_com("ISBLANK(v)", kd(q("Como chegamos nesse número"),
            linha("Entrou", brl("ent"), "pos") + " & " + linha("Saiu", '"− R$ " & FORMAT(sai, "#,0.00")', "neg") + " & " + linha("Sobrou", "txt", cls_dax="cls"),
            nota=q("Antes de separar o que você guardou")))))

M["HTML: Guardei"] = (
    'VAR v = [Guardei no mês]\n'
    'VAR pr = [% do que entrou que guardei]\n'
    'VAR p = IF(ISBLANK(pr), 0, MIN(pr, 1) * 100)\n'
    'VAR txt = IF(ISBLANK(v), "–", "R$ " & FORMAT(v, "#,0.00"))\n'
    'VAR sub = IF(ISBLANK(pr), "Sem entradas no período", "do que entrou foi guardado")\n'
    'VAR s = [Status em uso]\n'
    'VAR gp = CALCULATE(SUM(fato_lancamentos[valor]), fato_lancamentos[status] = s, dim_categoria[subcategoria] = "Transferência para poupança", fato_lancamentos[valor] > 0, REMOVEFILTERS(dim_conta))\n'
    'VAR gi = CALCULATE(SUM(fato_lancamentos[valor]), fato_lancamentos[status] = s, dim_categoria[subcategoria] = "Aporte em investimentos", fato_lancamentos[valor] > 0, REMOVEFILTERS(dim_conta))\n' +
    kpi("", "Quanto guardei", "vio", "txt", "p", '"gV"', '"v"', "sub",
        detalhe=so_com("ISBLANK(v)", kd(q("Onde você guardou"),
            linha("Poupança", brl("COALESCE(gp, 0)"), "vio") + " & " + linha("Investimentos", brl("COALESCE(gi, 0)"), "vio"),
            nota=q("Dinheiro separado, não gasto")))))

# ------------------------------------------------------------ KPIs páginas 3 e 4
M["HTML: Orçado do mês"] = (
    'VAR v = [Orçamento do mês]\n'
    'VAR p = IF(ISBLANK(v), 0, 100)\n' +
    kpi("", "Quanto você planejou gastar", "acc", 'IF(ISBLANK(v), "–", "R$ " & FORMAT(v, "#,0.00"))', "p", '"gC"', '"c"', '"Soma do orçamento de todas as categorias"',
        detalhe=so_com("ISBLANK(v)", kd(q("Maiores orçamentos do mês"), lista(f"VALUES({CAT})", CAT, "[Orçamento do mês]", 4)))))

M["HTML: Gasto no orçamento"] = (
    'VAR v = [Gasto com orçamento]\n'
    'VAR pr = [Orçamento gasto (%)]\n'
    'VAR p = IF(ISBLANK(pr), 0, MIN(pr, 1) * 100)\n'
    'VAR cls = IF(ISBLANK(pr), "neu", IF(pr > 1, "neg", IF(pr >= 0.9, "warn", "pos")))\n' +
    kpi("", "Quanto você gastou", '" & cls & "', 'IF(ISBLANK(v), "–", "R$ " & FORMAT(v, "#,0.00"))', "p",
        'IF(cls = "neg", "gP", IF(cls = "warn", "gA", "gG"))', 'IF(cls = "neg", "p", IF(cls = "warn", "w", "g"))',
        'IF(ISBLANK(pr), "Sem orçamento neste período", "do planejado já foi usado")',
        detalhe=so_com("ISBLANK(v)", kd(q("Onde você mais gastou do planejado"),
            lista(f"FILTER(VALUES({CAT}), NOT ISBLANK([Orçamento do mês]))", CAT, "[Gasto com orçamento]", 4,
                  fmt=brl("[Gasto com orçamento]") + ' & " <span class=\'unit\'>de R$ " & FORMAT([Orçamento do mês], "#,0.00") & "</span>"')))))

# Categorias estouradas: sem gasto realizado não há como dizer que ninguém estourou
M["HTML: Categorias estouradas"] = (
    'VAR estouradas = FILTER(VALUES(dim_categoria[categoria]), [Selo do orçamento] = "Estourou")\n'
    'VAR n = COUNTROWS(estouradas)\n'
    'VAR lista = CONCATENATEX(estouradas, dim_categoria[categoria], ", ", dim_categoria[categoria], ASC)\n'
    'VAR semOrc = ISBLANK([Orçamento do mês])\n'
    'VAR semGasto = ISBLANK([Gasto com orçamento])\n'
    'VAR ok = NOT semOrc && NOT semGasto\n'
    'VAR total = COUNTROWS(FILTER(VALUES(dim_categoria[categoria]), NOT ISBLANK([Orçamento do mês])))\n'
    'VAR p = IF(NOT ok, 0, IF(n = 0, 100, DIVIDE(n, total) * 100))\n'
    'VAR cls = IF(NOT ok, "neu", IF(n = 0, "pos", "neg"))\n'
    'RETURN "<div class=\'card kp hk\'>" & ' +
    ring("p", 'IF(n = 0, "gG", "gP")', 'IF(n = 0, "g", "p")', centro='IF(NOT ok, "–", IF(n = 0, "✓", "!"))') +
    ' & "<div class=\'kt\'><div class=\'lbl\'>Categorias que estouraram</div><div class=\'val " & cls & "\'>" & IF(NOT ok, "–", n) & "</div>'
    '<div class=\'sub\'>" & IF(semOrc, "Sem orçamento neste período", IF(semGasto, "Ainda sem gastos neste período", IF(n = 0, "Todas ficaram dentro do planejado", lista))) & "</div></div></div>" & ' +
    so_com("NOT ok", kd(q("Quem passou do planejado"),
        f'IF(n = 0, {nada("Nenhuma categoria passou do planejado")}, ' +
        lista("estouradas", CAT, "[Desvio do orçamento]", 4, fmt='"<span class=\'neg\'>+R$ " & FORMAT([Desvio do orçamento], "#,0.00") & " acima</span>"') + ')')))

M["HTML: Quanto tenho guardado"] = (
    'VAR v = [Quanto tenho guardado]\n'
    'VAR p = IF(ISBLANK(v), 0, 100)\n'
    'VAR ate = [Data de referência]\n'
    'VAR mesInv = DATE(YEAR(ate), MONTH(ate), 1)\n'
    'VAR inv = COALESCE(CALCULATE(SUM(fato_investimentos[saldo_final]), REMOVEFILTERS(dim_calendario), REMOVEFILTERS(dim_conta), fato_investimentos[mes_referencia] = mesInv), 0)\n'
    'VAR poup = v - inv\n' +
    kpi("", "Quanto tenho guardado", "vio", 'IF(ISBLANK(v), "–", "R$ " & FORMAT(v, "#,0.00"))', "p", '"gV"', '"v"',
        '"Poupança e investimentos" & IF(ISBLANK(v), "", " em " & FORMAT([Data de referência], "dd/mm/yyyy"))',
        detalhe=so_com("ISBLANK(v)", kd(q("Onde está o que você guardou"),
            linha("Poupança", brl("poup"), "vio") + " & " + linha("Investimentos", brl("inv"), "vio"),
            nota=q("Saldo da poupança mais o valor investido")))))

M["HTML: Quanto rendeu"] = (
    'VAR ac = [Quanto rendeu (acumulado)]\n'
    'VAR mes = [Quanto rendeu no período]\n'
    'VAR g = [Quanto tenho guardado]\n'
    'VAR p = IF(ISBLANK(ac) || ISBLANK(g) || g = 0, 0, MIN(ac / g, 1) * 100)\n'
    'VAR ate = [Data de referência]\n'
    'VAR mesInv = DATE(YEAR(ate), MONTH(ate), 1)\n'
    'VAR inv = COALESCE(CALCULATE(SUM(fato_investimentos[saldo_final]), REMOVEFILTERS(dim_calendario), REMOVEFILTERS(dim_conta), fato_investimentos[mes_referencia] = mesInv), 0)\n' +
    kpi("", "Quanto já rendeu", "pos", 'IF(ISBLANK(ac), "–", "R$ " & FORMAT(ac, "#,0.00"))', "p", '"gG"', '"g"',
        'IF(ISBLANK(mes), "Desde o início dos investimentos", "R$ " & FORMAT(mes, "#,0.00") & " neste período · o círculo mostra quanto do guardado já rendeu")', vazio="ISBLANK(ac)",
        detalhe=so_com("ISBLANK(ac)", kd(q("Como chegamos nesse número"),
            linha("Rendeu neste período", brl("COALESCE(mes, 0)"), "pos") + " & " + linha("Rendeu desde o início", brl("ac"), "pos") + " & " + linha("Dinheiro investido hoje", brl("inv")),
            nota=q("Rendimento real dos investimentos")))))

# ------------------------------------------------------------ menu lateral e títulos
ICONES = [
    "<svg viewBox='0 0 24 24'><rect x='3' y='3' width='7.5' height='7.5' rx='2'/><rect x='13.5' y='3' width='7.5' height='7.5' rx='2'/><rect x='3' y='13.5' width='7.5' height='7.5' rx='2'/><rect x='13.5' y='13.5' width='7.5' height='7.5' rx='2'/></svg>",
    "<svg viewBox='0 0 24 24'><path d='M7 20V5M7 5L3.5 8.5M7 5l3.5 3.5M17 4v15M17 19l-3.5-3.5M17 19l3.5-3.5'/></svg>",
    "<svg viewBox='0 0 24 24'><path d='M12 3a9 9 0 1 0 9 9h-9z'/><path d='M15 3.4A9 9 0 0 1 20.6 9H15z'/></svg>",
    "<svg viewBox='0 0 24 24'><circle cx='12' cy='12' r='9'/><circle cx='12' cy='12' r='5'/><circle cx='12' cy='12' r='1.2'/></svg>",
]
ROTULOS = ["Visão geral", "Fluxo de caixa", "Orçamento", "Metas e patrimônio"]
MENU_TOP, MENU_PASSO = 168, 76

def menu(ativo):
    itens = "".join(
        f"<div class='nv{' on' if i == ativo else ''}' style='top:{MENU_TOP + i * MENU_PASSO}px;animation-delay:{.12 + i * .08:.2f}s'>{ICONES[i]}{ROTULOS[i]}</div>"
        for i in range(4))
    return ("\"<div class='card sb'><div class='sbi'><div class='logo'><div class='lg'>R$</div><div><div class='lt'>Meu Dinheiro</div>"
            "<div class='ls'>Finanças pessoais</div></div></div><div class='mn-t'>MENU</div>" + itens + "</div></div>\"")
for i, nome in enumerate(["Visão geral", "Fluxo de caixa", "Orçamento", "Metas e patrimônio"]):
    M[f"HTML: Menu - {nome}"] = menu(i)

M["HTML: Menu - Progresso das metas"] = (
    'VAR p = [Meta: progresso (%)]\n'
    'VAR g = [Guardado na meta]\n'
    'VAR pc = IF(ISBLANK(p), 0, MIN(p, 1) * 100)\n'
    'RETURN "<div class=\'card mini hk\'>" & ' + ring("pc", '"gC"', '"c"', vazio="ISBLANK(p)") +
    ' & "<div><div class=\'lbl\'>Progresso das suas metas</div><div class=\'val acc\'>" & IF(ISBLANK(g), "–", "R$ " & FORMAT(g, "#,0")) & "</div></div></div>" & ' +
    so_com("ISBLANK(p)", kd(q("Progresso de cada meta"), lista("VALUES(dim_meta[nome_meta])", "dim_meta[nome_meta]", "[Meta: progresso (%)]", 4,
                                                                fmt='FORMAT([Meta: progresso (%)], "0%")'))))

def titulo(a, sub):
    return ("\"<div class='card ttl'><div><div class='ttl-a'>" + a + "</div><div class='ttl-b'>\" & " + sub + " & \"</div></div></div>\"")

SUB_PADRAO = '[Rótulo do período] & IF(ISBLANK([Aviso de período parcial]), "", " · " & [Aviso de período parcial])'
M["HTML: Título - Visão geral"] = titulo("Visão geral", SUB_PADRAO)
M["HTML: Título - Fluxo de caixa"] = titulo("Fluxo de caixa", SUB_PADRAO)
M["HTML: Título - Orçamento"] = titulo("Orçamento do mês", SUB_PADRAO)
M["HTML: Título - Metas e patrimônio"] = titulo("Metas e patrimônio", '"Posição em " & FORMAT([Data de referência], "dd/mm/yyyy") & " · " & [Rótulo do período]')


# ------------------------------------------------------------ botão "Filtros" (barra superior) e painel lateral
FUNIL = "<svg viewBox='0 0 24 24'><path d='M3 5h18l-7 8.5V20l-4-2v-4.5z'/></svg>"
MES_TXT = ('VAR nm = DISTINCTCOUNT(dim_calendario[mes_ano])\n'
           'VAR mes = IF(nm = 1, SELECTEDVALUE(dim_calendario[mes_ano]), IF(nm >= 24, "Todos os meses", nm & " meses"))\n')
M["HTML: Botão de filtros"] = (MES_TXT +
    'RETURN "<div class=\'card fb\'>' + FUNIL + '<div class=\'fb-t\'>Filtros</div><div class=\'fb-c\'><span class=\'chp\'>" & mes & "</span></div></div>"')
M["HTML: Botão de filtros (conta)"] = (MES_TXT +
    'VAR k = COUNTROWS(VALUES(dim_conta[nome_conta]))\n'
    'VAR conta = IF(ISFILTERED(dim_conta[nome_conta]), IF(k = 1, SELECTEDVALUE(dim_conta[nome_conta]), k & " contas"), "Todas as contas")\n'
    'RETURN "<div class=\'card fb\'>' + FUNIL + '<div class=\'fb-t\'>Filtros</div><div class=\'fb-c\'><span class=\'chp\'>" & mes & "</span><span class=\'chp\'>" & conta & "</span></div></div>"')

def painel(com_conta):
    pre = 'VAR rot = [Rótulo do período] & IF(ISBLANK([Aviso de período parcial]), "", " · " & [Aviso de período parcial])\nRETURN '
    topo = ("\"<div class='card pn'><div class='pni'><div class='pn-h'><div class='pn-ic'>" + FUNIL +
            "</div><div><div class='pn-t'>Filtros</div><div class='pn-s'>Escolha o período" + (" e a conta" if com_conta else "") + "</div></div></div>"
            "<div class='pn-x'>✕</div>"
            "<div class='pn-v' style='top:118px'><span>VOCÊ ESTÁ VENDO</span><b>\" & rot & \"</b></div>"
            "<div class='pn-l' style='top:206px'>ANO</div><div class='pn-l' style='top:318px'>MÊS</div>")
    conta = "<div class='pn-l' style='top:570px'>CONTA</div>" if com_conta else ""
    if com_conta:
        nota = "<div class='pn-f' style='top:858px'>O ano e o mês valem para as 4 páginas. A conta vale só para esta página.</div>"
    else:
        nota = "<div class='pn-f' style='top:574px'>Clique em um ano e em um mês. Os números e os gráficos mudam na hora, e a escolha vale para as 4 páginas.</div>"
    return pre + topo + conta + nota + "<div class='pn-ok'>Pronto</div></div></div>\""
M["HTML: Painel de filtros"] = painel(False)
M["HTML: Painel de filtros (conta)"] = painel(True)

# ------------------------------------------------------------ gráfico mês a mês (SVG animado)
TW = 240                    # largura do pop-up do gráfico (em unidades do SVG)

def grafico(series, W, H, titulo_txt, legenda_html, sem_dados="Sem dados no período", rotulos=None, extras=()):
    """series: lista de (medida, letra) com letra em a|b|v. Eixo X: meses realizados, ignorando o filtro de mês (destaca o mês escolhido).
    rotulos: nome de cada série no pop-up. extras: linhas extras do pop-up, (rótulo, medida, tipo) com tipo sinal|pos|vio."""
    S = [(m, l, {"a": "fG", "b": "fP", "v": "fV"}[l]) for m, l in series]
    dois = len(S) == 2
    col_b = ', "@b", COALESCE(CALCULATE(' + S[1][0] + '), 0)' if dois else ''
    col_e = "".join(f', "@e{k}", COALESCE(CALCULATE({m}), 0)' for k, (_, m, _) in enumerate(extras))
    vmax = 'MAXX(t1, MAX([@a], [@b]))' if dois else 'MAXX(t1, [@a])'
    ycols = '"@ya", MT + ch - DIVIDE([@a], topv) * ch' + (', "@yb", MT + ch - DIVIDE([@b], topv) * ch' if dois else '')

    def pts(col): return f'CONCATENATEX(t2, {f1("[@x]")} & "," & {f1(col)}, " ", [@i], ASC)'
    def area(p): return f'{f1("fx")} & "," & {f1("yb")} & " " & {p} & " " & {f1("lx")} & "," & {f1("yb")}'
    def dots(col, l):
        return (f'CONCATENATEX(t2, "<circle class=\'dt {l}\' cx=\'" & {f1("[@x]")} & "\' cy=\'" & {f1(col)} & "\' r=\'" & '
                f'IF(dim_calendario[ano_mes_ordem] = sel, "6.5", "3.8") & "\' style=\'animation-delay:" & {f0("700 + [@i] * 38")} & "ms\'/>", "", [@i], ASC)')
    def halo(col, l):
        return (f'IF(ISBLANK(isel), "", "<circle class=\'hl {l}\' cx=\'" & {f1("xsel")} & "\' cy=\'" & {f1("MAXX(FILTER(t2, [@i] = isel), " + col + ")")} & "\' r=\'7\'/>")')

    corpo = [
        f'VAR W = {W}', f'VAR H = {H}', 'VAR ML = 74', 'VAR MR = 22', 'VAR MT = 16', 'VAR MB = 36',
        'VAR cw = W - ML - MR', 'VAR ch = H - MT - MB', 'VAR yb = MT + ch',
        'VAR sel = MAX(dim_calendario[ano_mes_ordem])',
        'VAR base = CALCULATETABLE(SUMMARIZE(dim_calendario, dim_calendario[ano_mes_ordem], dim_calendario[mes_ano], dim_calendario[inicio_mes], dim_calendario[ano], dim_calendario[nome_mes_curto]), ALL(dim_calendario), dim_calendario[periodo_status] = "Realizado")',
        f'VAR t1 = ADDCOLUMNS(base, "@i", RANKX(base, dim_calendario[ano_mes_ordem], , ASC, DENSE), "@a", COALESCE(CALCULATE({S[0][0]}), 0){col_b}{col_e})',
        'VAR n = COUNTROWS(t1)',
        'VAR st = IF(n <= 1, cw, cw / (n - 1))',
        f'VAR vmax = {vmax}',
        'VAR mag = POWER(10, INT(LOG10(MAX(vmax, 1))))',
        'VAR stp = CEILING(MAX(vmax, 1) / 4, mag / 2)',
        'VAR topv = 4 * stp',
        f'VAR t2 = ADDCOLUMNS(t1, "@x", ML + IF(n <= 1, cw / 2, ([@i] - 1) * cw / (n - 1)), {ycols})',
        'VAR isel = MAXX(FILTER(t2, dim_calendario[ano_mes_ordem] = sel), [@i])',
        'VAR xsel = ML + IF(n <= 1, cw / 2, (isel - 1) * cw / (n - 1))',
        'VAR fx = ML',
        'VAR lx = ML + IF(n <= 1, cw / 2, cw)',
        'VAR grade = CONCATENATEX(GENERATESERIES(0, 4, 1), VAR k = [Value] VAR y = yb - k * ch / 4 RETURN '
        '"<line class=\'gl\' x1=\'" & ML & "\' x2=\'" & (W - MR) & "\' y1=\'" & ' + f1("y") + ' & "\' y2=\'" & ' + f1("y") + ' & "\'/>'
        '<text class=\'yl\' x=\'" & (ML - 12) & "\' y=\'" & ' + f1("y + 4.5") + ' & "\'>" & IF(k = 0, "R$ 0", "R$ " & FORMAT(k * stp / 1000, IF(MOD(k * stp, 1000) = 0, "0", "0.0"), "pt-BR") & " mil") & "</text>", "", [Value], ASC)',
        'VAR rotulos = CONCATENATEX(FILTER(t2, [@i] = isel || (MOD([@i] - 1, 3) = 0 && ABS([@i] - isel) >= 2)), '
        '"<text class=\'xl" & IF(dim_calendario[ano_mes_ordem] = sel, " xs", "") & "\' x=\'" & ' + f1("[@x]") + ' & "\' y=\'" & (H - 9) & "\'>" & FORMAT(dim_calendario[inicio_mes], "mmm/yy", "pt-BR") & "</text>", "", [@i], ASC)',
        'VAR guia = IF(ISBLANK(isel), "", "<line class=\'gd\' x1=\'" & ' + f1("xsel") + ' & "\' x2=\'" & ' + f1("xsel") + ' & "\' y1=\'" & MT & "\' y2=\'" & ' + f1("yb") + ' & "\'/>")',
    ]
    for idx, (m, l, fid) in enumerate(S):
        col = "[@ya]" if idx == 0 else "[@yb]"
        corpo += [f'VAR pts{idx} = {pts(col)}', f'VAR area{idx} = {area(f"pts{idx}")}', f'VAR dots{idx} = {dots(col, l)}', f'VAR halo{idx} = {halo(col, l)}']
    # pop-up ao passar o mouse: uma faixa invisível por mês + marcador + caixa com os números (CSS puro, sem script)
    nS, nE = len(S), len(extras)
    rot = rotulos or ["Valor"] * nS
    TY = 22
    alt = 58 + 28 * (nS + nE) + (10 if nE else 0)
    Y0 = TY + 56
    zona = [q("<g class='pt'><rect class='hz' x='"), f1("[@x] - st / 2"), q("' y='"), "MT", q("' width='"), f1("st"), q("' height='"), "(ch + MB)", q("'/>")]
    hv = [q("<g class='hv'><line class='hvl' x1='"), f1("[@x]"), q("' x2='"), f1("[@x]"), q("' y1='"), "MT", q("' y2='"), "yb", q("'/>")]
    for k, (m, l, fid) in enumerate(S):
        hv += [q(f"<circle class='hvd {l}' cx='"), f1("[@x]"), q("' cy='"), f1("[@ya]" if k == 0 else "[@yb]"), q("' r='7'/>")]
    hv.append(q("</g>"))
    tp = [q("<g class='tp'><rect class='tbg' x='"), f1("tx"), q(f"' y='{TY}' width='{TW}' height='{alt}' rx='12'/><text class='th' x='"), f1("tx + 16"),
          q(f"' y='{TY + 30}'>"), 'FORMAT(dim_calendario[inicio_mes], "mmmm yyyy", "pt-BR")', q("</text>")]
    for k, (m, l, fid) in enumerate(S):
        y = Y0 + 28 * k
        tp += [q(f"<circle class='td {l}' cx='"), f1("tx + 24"), q(f"' cy='{y - 5}' r='5'/><text class='tl' x='"), f1("tx + 38"),
               q(f"' y='{y}'>{rot[k]}</text><text class='tv' x='"), f1(f"tx + {TW - 16}"), q(f"' y='{y}'>"), brl("[@a]" if k == 0 else "[@b]"), q("</text>")]
    for k, (lab, m, kind) in enumerate(extras):
        y = Y0 + 28 * (nS + k) + 10
        cls = f'IF([@e{k}] < 0, "neg", "pos")' if kind == "sinal" else q(kind)
        val = brl_sinal(f"[@e{k}]") if kind == "sinal" else brl(f"[@e{k}]")
        if k == 0:
            tp += [q("<line class='tsep' x1='"), f1("tx + 16"), q("' x2='"), f1(f"tx + {TW - 16}"), q(f"' y1='{y - 23}' y2='{y - 23}'/>")]
        tp += [q("<text class='tl' x='"), f1("tx + 16"), q(f"' y='{y}'>{lab}</text><text class='tv "), cls, q("' x='"), f1(f"tx + {TW - 16}"), q(f"' y='{y}'>"), val, q("</text>")]
    tp.append(q("</g>"))
    corpo.append('VAR zonas = CONCATENATEX(t2, VAR tx = IF([@x] > ML + cw * 0.55, [@x] - 16 - ' + str(TW) + ', [@x] + 16) RETURN ' +
                 " & ".join(zona + hv + tp + [q("</g>")]) + ', "", [@i], ASC)')
    svg_fundo = " & ".join(f'"<polygon class=\'ar\' fill=\'url(#{fid})\' points=\'" & area{i} & "\'/>"' for i, (m, l, fid) in enumerate(S))
    svg_linhas = " & ".join(f'"<polyline class=\'ln {l}\' pathLength=\'1\' points=\'" & pts{i} & "\'/>"' for i, (m, l, fid) in enumerate(S))
    svg_pontos = " & ".join(f'dots{i} & halo{i}' for i in range(len(S)))
    corpo.append(
        'RETURN "<div class=\'card\'><div class=\'hd\'><div class=\'lbl\'>' + titulo_txt + '</div><div class=\'lgd\'>' + legenda_html + '</div></div>" & '
        f'IF(n = 0, "<div class=\'sub\'>{sem_dados}</div>", '
        '"<svg class=\'chart\' viewBox=\'0 0 " & W & " " & H & "\'>' + DEFS + '" & grade & guia & ' + svg_fundo + ' & ' + svg_linhas + ' & rotulos & ' + svg_pontos + ' & zonas & "</svg>") & "</div>"')
    return "\n".join(corpo)

LEG_ES = "<span><span class='dot c-pos'></span>Entrou</span><span><span class='dot c-neg'></span>Saiu</span>"
EX_ES = (("Sobrou", "[Quanto sobrou]", "sinal"),)
M["HTML: Mês a mês"] = grafico([("[Quanto entrou]", "a"), ("[Quanto saiu]", "b")], 950, 280, "Mês a mês: o que entrou e o que saiu", LEG_ES,
                               rotulos=["Entrou", "Saiu"], extras=EX_ES)
M["HTML: Mês a mês (grande)"] = grafico([("[Quanto entrou]", "a"), ("[Quanto saiu]", "b")], 990, 306, "Mês a mês: o que entrou e o que saiu", LEG_ES,
                                        rotulos=["Entrou", "Saiu"], extras=EX_ES)
M["HTML: Evolução do guardado"] = grafico([("[Quanto tenho guardado]", "v")], 652, 390, "Quanto tenho guardado, mês a mês",
                                          "<span><span class='dot c-gua'></span>Poupança e investimentos</span>",
                                          rotulos=["Total guardado"], extras=(("Guardei no mês", "[Guardei no mês]", "vio"), ("Rendeu no mês", "[Quanto rendeu no período]", "pos")))

# ------------------------------------------------------------ para onde foi o dinheiro (rosca + legenda)
def seg(i, p, c, cor):
    return ("<circle class='dseg t" + str(i) + "' cx='55' cy='55' r='40' pathLength='100' stroke='" + cor + "' style='stroke-dasharray:\" & " + f1(f"MAX({p} - 0.5, 0)") + " & \" 100;stroke-dashoffset:-\" & " + f1(c) + " & \"'/>")

GP = ('CALCULATE(SUM(fato_lancamentos[valor]), fato_lancamentos[status] = {st}, dim_categoria[subcategoria] = "Transferência para poupança", '
      'fato_lancamentos[valor] > 0, REMOVEFILTERS(dim_conta){rm})')
GI = ('CALCULATE(SUM(fato_lancamentos[valor]), fato_lancamentos[status] = {st}, dim_categoria[subcategoria] = "Aporte em investimentos", '
      'fato_lancamentos[valor] > 0, REMOVEFILTERS(dim_conta){rm})')
NEC, DES = 'dim_categoria[grupo] = "Necessidades"', 'dim_categoria[grupo] = "Desejos"'
FIXA, VARI = 'dim_categoria[natureza] = "Fixa"', 'dim_categoria[natureza] = "Variável"'

M["HTML: Para onde foi o dinheiro"] = (
    'VAR e = [Quanto entrou]\n'
    'VAR ess = COALESCE([Essencial], 0)\n'
    'VAR laz = COALESCE([Lazer e desejos], 0)\n'
    'VAR gua = COALESCE([Guardei no mês], 0)\n'
    'VAR sob = [Sobrou ou faltou]\n'
    'VAR sai = COALESCE([Quanto saiu], 0)\n'
    'VAR s = [Status em uso]\n'
    'VAR gp = ' + GP.format(st="s", rm="") + '\n'
    'VAR gi = ' + GI.format(st="s", rm="") + '\n'
    'VAR base = MAX(e, ess + laz + gua)\n'
    'VAR pEss = DIVIDE(ess, base, 0) * 100\n'
    'VAR pLaz = DIVIDE(laz, base, 0) * 100\n'
    'VAR pGua = DIVIDE(gua, base, 0) * 100\n'
    'VAR pSob = DIVIDE(MAX(sob, 0), base, 0) * 100\n'
    'VAR clsSob = IF(sob < 0, "neg", "acc")\n'
    'VAR txtSob = IF(sob < 0, "−R$ " & FORMAT(-sob, "#,0.00"), "R$ " & FORMAT(sob, "#,0.00"))\n'
    'VAR cab = "<div class=\'card\'><div class=\'hd\'><div class=\'lbl\'>Para onde foi o dinheiro</div></div>"\n'
    'RETURN IF(ISBLANK(e), cab & "<div class=\'sub\'>Sem entradas no período</div></div>",\n'
    'cab & "<div class=\'donut\'><div class=\'dw\'><svg viewBox=\'0 0 110 110\'>' + DEFS + '<circle class=\'rt\' cx=\'55\' cy=\'55\' r=\'40\' style=\'stroke-width:15\'/>' +
    seg(1, "pEss", "0", "#5B8CFF") + seg(2, "pLaz", "pEss", "#FFC857") + seg(3, "pGua", "pEss + pLaz", "#B07CFF") + seg(4, "pSob", "pEss + pLaz + pGua", "#22D3EE") +
    '</svg><div class=\'dc\'><span>Entrou</span><b>R$ " & FORMAT(e, "#,0") & "</b></div></div><div class=\'dl\'>" &\n'
    '"<div class=\'leg t1\'><span class=\'dot c-ess\'></span><span class=\'leg-n\'>Essencial</span><span class=\'leg-v\'>R$ " & FORMAT(ess, "#,0.00") & "</span><span class=\'leg-p\'>" & FORMAT(DIVIDE(ess, e), "0%") & "</span></div>" &\n'
    '"<div class=\'leg t2\'><span class=\'dot c-laz\'></span><span class=\'leg-n\'>Lazer e desejos</span><span class=\'leg-v\'>R$ " & FORMAT(laz, "#,0.00") & "</span><span class=\'leg-p\'>" & FORMAT(DIVIDE(laz, e), "0%") & "</span></div>" &\n'
    '"<div class=\'leg t3\'><span class=\'dot c-gua\'></span><span class=\'leg-n\'>Guardei</span><span class=\'leg-v\'>R$ " & FORMAT(gua, "#,0.00") & "</span><span class=\'leg-p\'>" & FORMAT(DIVIDE(gua, e), "0%") & "</span></div>" &\n'
    '"<div class=\'leg t4\'><span class=\'dot " & IF(sob < 0, "c-neg", "c-sob") & "\'></span><span class=\'leg-n\'>" & IF(sob < 0, "Faltou (saiu do saldo)", "Sobrou na conta") & "</span><span class=\'leg-v " & clsSob & "\'>" & txtSob & "</span><span class=\'leg-p\'>" & FORMAT(DIVIDE(sob, e), "0%") & "</span></div>" &\n'
    '"</div></div></div>" & \n' +
    kd('"Essencial: " & FORMAT(DIVIDE(ess, e), "0%") & " do que entrou"', lista(subcats(NEC), SUBCAT, f"CALCULATE([Quanto saiu], {NEC})", 5), q("Contas da casa, mercado, saúde, transporte e estudos"), "d1") + ' & \n' +
    kd('"Lazer e desejos: " & FORMAT(DIVIDE(laz, e), "0%") & " do que entrou"', lista(subcats(DES), SUBCAT, f"CALCULATE([Quanto saiu], {DES})", 5), q("Restaurantes, delivery, assinaturas, compras e passeios"), "d2") + ' & \n' +
    kd('"Você guardou " & FORMAT(DIVIDE(gua, e), "0%") & " do que entrou"', linha("Poupança", brl("COALESCE(gp, 0)"), "vio") + " & " + linha("Investimentos", brl("COALESCE(gi, 0)"), "vio"),
       q("Dinheiro separado, não gasto"), "d3") + ' & \n' +
    kd('IF(sob < 0, "Por que faltou dinheiro", "Por que sobrou dinheiro")',
       linha("Entrou", brl("e"), "pos") + " & " + linha("Saiu", '"− R$ " & FORMAT(sai, "#,0.00")', "neg") + " & " + linha("Guardei", '"− R$ " & FORMAT(gua, "#,0.00")', "vio") +
       " & " + linha("Ficou na conta", "txtSob", cls_dax="clsSob"), None, "d4") + ')')

# ------------------------------------------------------------ aviso do orçamento (medidor + texto)
M["HTML: Aviso do orçamento"] = (
    'VAR o = [Orçamento do mês]\n'
    'VAR g = [Gasto com orçamento]\n'
    'VAR pct = [Orçamento gasto (%)]\n'
    'VAR estouradas = FILTER(VALUES(dim_categoria[categoria]), [Selo do orçamento] = "Estourou")\n'
    'VAR n = COUNTROWS(estouradas)\n'
    'VAR lista = CONCATENATEX(estouradas, dim_categoria[categoria], ", ", dim_categoria[categoria], ASC)\n'
    'VAR vazio = ISBLANK(g)\n'
    'VAR cls = IF(vazio, "neu", IF(pct > 1, "neg", IF(pct >= 0.9, "warn", "pos")))\n'
    'VAR p = IF(ISBLANK(pct), 0, MIN(pct, 1) * 100)\n'
    'VAR t = IF(ISBLANK(pct), 0, pct * 100)\n'
    'VAR cab = "<div class=\'card hk\'><div class=\'hd\'><div class=\'lbl\'>Seu orçamento do mês</div></div>"\n'
    'RETURN IF(ISBLANK(o), cab & "<div class=\'sub\'>Sem orçamento definido neste período</div></div>",\n'
    'cab & "<div class=\'gauge\'>" & ' + ring("p", 'IF(cls = "neg", "gP", IF(cls = "warn", "gA", IF(cls = "neu", "gC", "gG")))',
                                         'IF(cls = "neg", "p", IF(cls = "warn", "w", IF(cls = "neu", "c", "g")))', t="t", vazio="vazio") + ' & '
    '"<div><div class=\'val " & cls & "\'>" & IF(vazio, "–", "R$ " & FORMAT(g, "#,0.00")) & "</div><div class=\'sub\'>" & IF(vazio, "Ainda sem gastos neste período · ", "gastos de ") & IF(vazio, "", "") & "R$ " & FORMAT(o, "#,0.00") & " planejados</div>" &\n'
    'IF(vazio, "<div class=\'note neu\'>Quando houver gastos, a comparação aparece aqui</div>", IF(n = 0, "<div class=\'note pos\'>✓ Nenhuma categoria estourou</div>", "<div class=\'note neg\'>▲ " & n & IF(n = 1, " categoria estourou: ", " categorias estouraram: ") & lista & "</div>")) & "</div></div></div>" & ' +
    so_com("vazio", kd(q("Categorias mais perto do limite"),
        lista(f"FILTER(VALUES({CAT}), NOT ISBLANK([Orçamento do mês]) && NOT ISBLANK([Gasto com orçamento]))", CAT, "[Orçamento gasto (%)]", 5,
              fmt='"<span class=\'" & IF([Orçamento gasto (%)] > 1, "neg", IF([Orçamento gasto (%)] >= 0.9, "warn", "pos")) & "\'>" & FORMAT([Orçamento gasto (%)], "0%") & "</span> <span class=\'unit\'>R$ " & FORMAT([Gasto com orçamento], "#,0.00") & " de " & FORMAT([Orçamento do mês], "#,0.00") & "</span>"'),
        q("Quanto de cada orçamento já foi usado"))) + ')')

# ------------------------------------------------------------ cartão: linha de fatura (balão: onde mais gastou)
M["HTML: Linha do cartão"] = (
    'VAR nome = SELECTEDVALUE(dim_conta[nome_conta])\n'
    'VAR fat = [Fatura em aberto]\n'
    'VAR lim = [Limite do cartão]\n'
    'VAR livre = [Limite que ainda posso usar]\n'
    'VAR uso = DIVIDE(fat, lim, 0)\n'
    'VAR cls = IF(uso >= 0.85, "neg", IF(uso >= 0.6, "warn", "pos"))\n'
    'VAR det = ' + lista(subcats(), SUBCAT, "[Quanto saiu]", 3) + '\n'
    'VAR bal = ' + rb('"Você usou " & FORMAT(uso, "0%") & " do limite · compras do mês"', 'IF(det = "", ' + nada("Sem compras neste período") + ', det)') + '\n'
    'RETURN IF(ISBLANK(fat),\n'
    '"<div class=\'crow\'><div class=\'ch\'><span class=\'cn\'>" & nome & "</span><span class=\'cv neu\'>–</span></div><div class=\'track\'><div class=\'fill bg-acc\' style=\'width:0%\'></div></div><div class=\'sub\'>Sem dados realizados neste período</div></div>",\n'
    '"<div class=\'crow hr\'><div class=\'ch\'><span class=\'cn\'>" & nome & "</span><span class=\'cv " & cls & "\'>R$ " & FORMAT(fat, "#,0.00") & " <span class=\'unit\'>ainda não pago</span></span></div><div class=\'track\'><div class=\'fill bg-" & cls & "\' style=\'width:" & FORMAT(MIN(uso, 1) * 100, "0.0", "en-US") & "%\'></div></div><div class=\'sub\'>Limite que ainda posso usar: <b>R$ " & FORMAT(livre, "#,0.00") & "</b> de R$ " & FORMAT(lim, "#,0.00") & "</div>" & bal & "</div>")')

# ------------------------------------------------------------ faixa de meta (balão: como a meta foi planejada)
M["HTML: Linha da meta"] = (
    'VAR nome = SELECTEDVALUE(dim_meta[nome_meta])\n'
    'VAR g = [Guardado na meta]\n'
    'VAR alvo = [Alvo da meta]\n'
    'VAR p = [Meta: progresso (%)]\n'
    'VAR falta = [Meta: falta]\n'
    'VAR meses = [Meta: meses restantes]\n'
    'VAR cheg = [Meta: chega em]\n'
    'VAR selo = [Meta: selo de prazo]\n'
    'VAR inicio = CALCULATE(MAX(dim_meta[data_inicio]))\n'
    'VAR vi = CALCULATE(MAX(dim_meta[valor_inicial]))\n'
    'VAR dataAlvo = CALCULATE(MAX(dim_meta[data_alvo]))\n'
    'VAR ap = [Aporte mensal planejado]\n'
    'VAR futuro = NOT [Período com dados realizados]\n'
    'VAR cls = IF(selo = "Atrasada", "neg", "pos")\n'
    'VAR chip = IF(selo = "Atrasada", "▲ Atrasada", IF(selo = "Meta batida", "★ Meta batida", IF(selo = "No prazo", "✓ No prazo", "")))\n'
    'VAR prazo = IF(ISBLANK(cheg), "", " · chega em " & FORMAT(cheg, "mmm/yyyy") & " (" & meses & IF(meses = 1, " mês)", " meses)"))\n'
    'VAR bal = ' + rb(q("Como esta meta foi planejada"),
        linha("Começou em", 'FORMAT(inicio, "mmm/yyyy")') + " & " + linha("Já tinha guardado", brl("vi")) + " & " +
        linha("Aporte planejado por mês", brl("ap")) + " & " + linha("Prazo combinado", 'FORMAT(dataAlvo, "mmm/yyyy")')) + '\n'
    'RETURN IF(ISBLANK(g),\n'
    '"<div class=\'mrow hr\'><div class=\'mh\'><div class=\'mn\'>" & nome & "</div><div class=\'chip " & IF(futuro, "chip-neu\'>Sem dados deste mês", "chip-warn\'>Ainda não começou") & "</div></div><div class=\'track\'><div class=\'fill bg-acc\' style=\'width:0%\'></div></div><div class=\'mf\'><span>Meta de <b>R$ " & FORMAT(alvo, "#,0.00") & "</b></span><span>" & IF(futuro, "Escolha um mês já realizado para ver o progresso", "Os aportes começam em " & FORMAT(inicio, "mmm/yyyy")) & "</span></div>" & bal & "</div>",\n'
    '"<div class=\'mrow hr\'><div class=\'mh\'><div class=\'mn\'>" & nome & "</div><div class=\'chip chip-" & cls & "\'>" & chip & "</div></div><div class=\'track\'><div class=\'fill bg-acc\' style=\'width:" & FORMAT(MIN(p, 1) * 100, "0.0", "en-US") & "%\'></div></div><div class=\'mf\'><span><b>R$ " & FORMAT(g, "#,0.00") & "</b> de R$ " & FORMAT(alvo, "#,0.00") & " (" & FORMAT(p, "0%") & ")</span><span>Faltam R$ " & FORMAT(falta, "#,0.00") & prazo & "</span></div>" & bal & "</div>")')

# ------------------------------------------------------------ orçamento por categoria: linha (balão: onde o dinheiro foi)
M["HTML: Linha do orçamento"] = (
    'VAR nome = SELECTEDVALUE(dim_categoria[categoria])\n'
    'VAR o = [Orçamento do mês]\n'
    'VAR g = COALESCE([Saiu (todas as contas)], 0)\n'
    'VAR esc = MAX(o, g) * 1.12\n'
    'VAR wg = FORMAT(MAX(DIVIDE(g, esc, 0), 0) * 100, "0.0", "en-US")\n'
    'VAR mk = FORMAT(DIVIDE(o, esc, 0) * 100, "0.0", "en-US")\n'
    'VAR selo = [Selo do orçamento]\n'
    'VAR futuro = NOT [Período com dados realizados]\n'
    'VAR cls = IF(futuro, "neu", IF(selo = "Estourou", "neg", IF(selo = "Sem orçamento", "warn", "pos")))\n'
    'VAR chip = IF(futuro, "Sem gastos ainda", IF(selo = "Estourou", "▲ Estourou", IF(selo = "Sem orçamento", "Sem orçamento", "✓ Dentro")))\n'
    'VAR acima = IF(selo = "Estourou" && NOT futuro, " <span class=\'neg\'>(R$ " & FORMAT(g - o, "#,0.00") & " acima)</span>", "")\n'
    'VAR det = ' + lista(subcats(), SUBCAT, "[Saiu (todas as contas)]", 4) + '\n'
    'VAR bal = ' + rb('nome & ": onde o dinheiro foi"', 'IF(det = "", ' + nada("Sem gastos neste período") + ', det)') + '\n'
    'RETURN "<div class=\'orow hr\'><div class=\'on\'>" & nome & "</div><div class=\'otrack\'><div class=\'ofill bg-" & IF(cls = "neu", "acc", cls) & "\' style=\'width:" & wg & "%\'></div>" & IF(ISBLANK(o), "", "<div class=\'omark\' style=\'left:" & mk & "%\'></div>") & "</div><div class=\'ov\'>" & IF(g < 0, "−R$ " & FORMAT(-g, "#,0.00"), "R$ " & FORMAT(g, "#,0.00")) & IF(ISBLANK(o), "", " <span class=\'unit\'>de R$ " & FORMAT(o, "#,0.00") & "</span>") & acima & "</div><div class=\'chip chip-" & cls & "\'>" & chip & "</div>" & bal & "</div>"')

# ------------------------------------------------------------ fixo e variável / ainda previsto (páginas 2)
M["HTML: Fixo e variável"] = (
    'VAR fx = COALESCE([Gasto fixo], 0)\n'
    'VAR vr = COALESCE([Gasto variável], 0)\n'
    'VAR tot = fx + vr\n'
    'VAR cab = "<div class=\'card\'><div class=\'lbl\'>Gasto fixo e gasto variável</div>"\n'
    'RETURN IF(tot = 0, cab & "<div class=\'sub\'>Sem saídas no período</div></div>",\n'
    'cab & "<div class=\'stack\'><div class=\'seg c-ess t1\' style=\'width:" & FORMAT(DIVIDE(fx, tot) * 100, "0.0", "en-US") & "%\'></div><div class=\'seg c-laz t2\' style=\'width:" & FORMAT(DIVIDE(vr, tot) * 100, "0.0", "en-US") & "%\'></div></div>" &\n'
    '"<div class=\'leg t1\'><span class=\'dot c-ess\'></span><span class=\'leg-n\'>Fixo (se repete todo mês)</span><span class=\'leg-v\'>R$ " & FORMAT(fx, "#,0.00") & "</span><span class=\'leg-p\'>" & FORMAT(DIVIDE(fx, tot), "0%") & "</span></div>" &\n'
    '"<div class=\'leg t2\'><span class=\'dot c-laz\'></span><span class=\'leg-n\'>Variável (muda de mês para mês)</span><span class=\'leg-v\'>R$ " & FORMAT(vr, "#,0.00") & "</span><span class=\'leg-p\'>" & FORMAT(DIVIDE(vr, tot), "0%") & "</span></div></div>" & \n' +
    kd(q("Gastos fixos: se repetem todo mês"), lista(subcats(FIXA), SUBCAT, f"CALCULATE([Quanto saiu], {FIXA})", 5), None, "d1") + ' & \n' +
    kd(q("Gastos variáveis: mudam de mês para mês"), lista(subcats(VARI), SUBCAT, f"CALCULATE([Quanto saiu], {VARI})", 5), None, "d2") + ')')

M["HTML: Ainda previsto"] = (
    'VAR a = [Ainda previsto: vai entrar]\n'
    'VAR b = [Ainda previsto: vai sair]\n'
    'VAR c = [Ainda previsto: vou guardar]\n'
    'VAR gp = ' + GP.format(st='"Previsto"', rm=", REMOVEFILTERS(dim_calendario)") + '\n'
    'VAR gi = ' + GI.format(st='"Previsto"', rm=", REMOVEFILTERS(dim_calendario)") + '\n'
    'RETURN "<div class=\'card\'><div class=\'lbl\'>O que ainda está previsto até o fim do ano</div>" &\n'
    '"<div class=\'leg t1\'><span class=\'dot c-gua\'></span><span class=\'leg-n\'>Vai entrar</span><span class=\'leg-v pos\'>" & IF(ISBLANK(a), "–", "R$ " & FORMAT(a, "#,0.00")) & "</span></div>" &\n'
    '"<div class=\'leg t2\'><span class=\'dot c-neg\'></span><span class=\'leg-n\'>Vai sair</span><span class=\'leg-v neg\'>" & IF(ISBLANK(b), "–", "R$ " & FORMAT(b, "#,0.00")) & "</span></div>" &\n'
    '"<div class=\'leg t3\'><span class=\'dot c-ess\'></span><span class=\'leg-n\'>Vou guardar</span><span class=\'leg-v acc\'>" & IF(ISBLANK(c), "–", "R$ " & FORMAT(c, "#,0.00")) & "</span></div>" &\n'
    '"<div class=\'sub\'>Só o que já está programado: contas fixas, parcelas e aportes.</div></div>" & \n' +
    kd(q("O que ainda vai entrar"), 'IF(ISBLANK(a), ' + nada("Nada previsto") + ', ' + lista(subcats(), SUBCAT, "[Ainda previsto: vai entrar]", 4) + ')', None, "d1") + ' & \n' +
    kd(q("O que ainda vai sair"), 'IF(ISBLANK(b), ' + nada("Nada previsto") + ', ' + lista(subcats(), SUBCAT, "[Ainda previsto: vai sair]", 5) + ')', None, "d2") + ' & \n' +
    kd(q("O que ainda vai ser guardado"), linha("Poupança", brl("COALESCE(gp, 0)"), "vio") + " & " + linha("Investimentos", brl("COALESCE(gi, 0)"), "vio"), None, "d3"))

# ------------------------------------------------------------ escrita no TMDL
def bloco(nome, expr):
    corpo = "\n".join("\t\t\t\t" + ln for ln in expr.split("\n"))
    return nome, corpo

linhas = open(TMDL, encoding="utf-8").read().split("\n")
# localiza blocos de medidas existentes
ini = [i for i, l in enumerate(linhas) if l.startswith("\tmeasure ")]
def nome_de(l): return re.match(r"\tmeasure ('?)(.+?)\1\s*(=|$)", l).group(2)
blocos = {}
for k, i in enumerate(ini):
    fim = len(linhas)
    for j in range(i + 1, len(linhas)):
        if linhas[j].startswith("\t") and not linhas[j].startswith("\t\t") and linhas[j].strip():
            fim = j; break
    blocos[nome_de(linhas[i])] = (i, fim)

tags = {}
for nome, (i, fim) in blocos.items():
    for l in linhas[i:fim]:
        if "lineageTag:" in l: tags[nome] = l.split("lineageTag:")[1].strip()

def novo_bloco(nome, expr):
    tag = tags.get(nome) or str(uuid.uuid4())
    q = f"'{nome}'" if re.search(r"[^A-Za-z0-9_]", nome) else nome
    corpo = "\n".join("\t\t\t\t" + ln for ln in expr.split("\n"))
    return [f"\tmeasure {q} =", corpo, "\t\tisHidden", f"\t\tdisplayFolder: {PASTA}", f"\t\tlineageTag: {tag}", ""]

# remove blocos a regenerar e insere os novos antes de "column Medidas"
apagar = set()
for nome in M:
    if nome in blocos:
        i, fim = blocos[nome]
        apagar.update(range(i, fim))
restante = [l for k, l in enumerate(linhas) if k not in apagar]
pos_col = next(i for i, l in enumerate(restante) if l.startswith("\tcolumn "))
novos = []
for nome, expr in M.items(): novos += novo_bloco(nome, expr.strip())
restante[pos_col:pos_col] = novos
open(TMDL, "w", encoding="utf-8", newline="\n").write("\n".join(restante))
print("medidas HTML reescritas:", len(M))
