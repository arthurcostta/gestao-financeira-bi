#!/usr/bin/env python3
# Gera tema, páginas e visuais PBIR do relatório Gestão Financeira (tema escuro estilo fintech).
import hashlib, json, os, shutil, sys

REP = sys.argv[1]                       # .../Gestão-Financeira.Report
PAGINAS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["1", "2", "3", "4"]
DEF = os.path.join(REP, "definition")
SCH = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
VC = f"{SCH}/visualContainer/2.8.0/schema.json"       # o Desktop regrava alguns visuais como 2.15.0 (esquema não publicado, o validador dá 404); o conteúdo é o mesmo
PGS = f"{SCH}/page/2.1.0/schema.json"
HTML = "htmlContent443BE3AD55E043BF878BED274D3A6855"

# ------------------------------------------------------------------ paleta e CSS (tokens.py)
from tokens import BG, SIDE, CARD, CARD2, BORDA, TXT, TXT2, MUTED, POS, NEG, WARN, ACC, CYAN, VIOLET, css
TEAL = CYAN
CSS = css()

# ------------------------------------------------------------------ helpers PBIR
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def s(t): return lit("'" + t.replace("'", "''") + "'")
def b(x): return lit("true" if x else "false")
def num(n): return lit(f"{n}D")
def inteiro(n): return lit(f"{n}L")
def cor(h): return {"solid": {"color": s(h)}}
def meas(tab, prop): return {"Measure": {"Expression": {"SourceRef": {"Entity": tab}}, "Property": prop}}
def col(tab, prop): return {"Column": {"Expression": {"SourceRef": {"Entity": tab}}, "Property": prop}}
def proj_m(prop, tab="Medidas"): return {"field": meas(tab, prop), "queryRef": f"{tab}.{prop}", "nativeQueryRef": prop}
def proj_c(tab, prop, active=True):
    d = {"field": col(tab, prop), "queryRef": f"{tab}.{prop}", "nativeQueryRef": prop}
    if active: d["active"] = True
    return d
def vid(txt): return hashlib.md5(txt.encode("utf-8")).hexdigest()[:20]

def filtro_in(nome, tab, prop, valores, negar=False):
    cond = {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": prop}}],
                   "Values": [[{"Literal": {"Value": "'" + v + "'"}}] for v in valores]}}
    if negar: cond = {"Not": {"Expression": cond}}
    return {"name": nome, "field": col(tab, prop), "type": "Categorical",
            "filter": {"Version": 2, "From": [{"Name": "d", "Entity": tab, "Type": 0}], "Where": [{"Condition": cond}]}}

def container(titulo=None, modo="card"):
    """modo: card (fundo e borda do tema) | nu (transparente) | lateral (menu)."""
    o = {}
    if titulo:
        o["title"] = [{"properties": {"show": b(True), "text": s(titulo), "fontColor": cor(TXT), "fontSize": num(19),
                                      "bold": b(True), "alignment": s("left")}}]
    else:
        o["title"] = [{"properties": {"show": b(False)}}]
    o["subTitle"] = [{"properties": {"show": b(False)}}]
    if modo == "nu":
        o["background"] = [{"properties": {"show": b(False)}}]
        o["border"] = [{"properties": {"show": b(False)}}]
    elif modo == "painel":
        o["background"] = [{"properties": {"show": b(True), "color": cor(CARD), "transparency": num(0)}}]
        o["border"] = [{"properties": {"show": b(True), "color": cor(CARD), "radius": num(0), "width": num(0)}}]
    elif modo == "lateral":
        o["background"] = [{"properties": {"show": b(True), "color": cor(SIDE), "transparency": num(0)}}]
        o["border"] = [{"properties": {"show": b(True), "color": cor(SIDE), "radius": num(0), "width": num(0)}}]
    return o

class Pagina:
    def __init__(self, pid, nome):
        self.pid, self.nome, self.visuais, self.inter, self.z = pid, nome, [], [], 0
        self.painel = []        # (nome do visual, visualType) dos elementos que abrem e fecham juntos
        self.bm_abrir = vid(pid + "bm-abrir")
        self.bm_fechar = vid(pid + "bm-fechar")
    def add_painel(self, nome, x, y, w, h, visual, filtros=None):
        """Elemento do painel de filtros: nasce oculto; os indicadores o mostram e o escondem."""
        n = self.add(nome, x, y, w, h, visual, filtros=filtros, extra={"isHidden": True})
        self.painel.append((n, visual["visualType"]))
        return n
    def add(self, nome, x, y, w, h, visual, filtros=None, extra=None):
        self.z += 1
        d = {"$schema": VC, "name": vid(self.pid + nome),
             "position": {"x": x, "y": y, "z": self.z * 1000, "width": w, "height": h, "tabOrder": self.z * 1000},
             "visual": visual}
        if filtros: d["filterConfig"] = {"filters": filtros}
        if extra: d.update(extra)
        self.visuais.append((nome, d))
        return d["name"]
    def nome_visual(self, nome):
        return vid(self.pid + nome)

def html_visual(medida, modo="card"):
    return {"visualType": HTML,
            "query": {"queryState": {"content": {"projections": [proj_m(medida)]}}},
            "objects": {"stylesheet": [{"properties": {"stylesheet": s(CSS)}}],
                        "crossFilter": [{"properties": {"enabled": b(False)}}],
                        "compatibility": [{"properties": {"legacyRendering": b(True)}}]},   # "usar renderização legada (v1)": é o que os visuais já usavam nos testes (sem o marcador, o Desktop liga sozinho)
            "visualContainerObjects": container(modo=modo),
            "drillFilterOtherVisuals": True}

def titulo_html(medida): return html_visual(medida, "nu")
def kpi_html(m): return html_visual(m)

PAGINAS_INFO = [("9c3d05efe27ccee96ed5", "Visão geral"), (vid("pagina-fluxo-de-caixa"), "Fluxo de caixa"),
                (vid("pagina-orcamento"), "Orçamento"), (vid("pagina-metas-e-patrimonio"), "Metas e patrimônio")]

def botao_acao(link, fill=("#FFFFFF", 100), hover=("#FFFFFF", 90), texto=None, raio=14, cor_texto=None):
    """Botão de ação. link: propriedades do visualLink. Sem texto, fica transparente por cima de um desenho em HTML."""
    d, h = {"id": "default"}, {"id": "hover"}
    obj = {
        "icon": [{"properties": {"shapeType": s("blank")}, "selector": d}],
        "fill": [{"properties": {"show": b(True), "fillColor": cor(fill[0]), "transparency": num(fill[1])}, "selector": d},
                 {"properties": {"show": b(True), "fillColor": cor(hover[0]), "transparency": num(hover[1])}, "selector": h}],
        "outline": [{"properties": {"show": b(False)}, "selector": d}],
        "shape": [{"properties": {"tileShape": s("rectangleRounded" if raio else "rectangle"), "roundEdge": inteiro(raio)}}]}
    if texto:
        obj["text"] = [{"properties": {"show": b(True), "text": s(texto), "fontColor": cor(cor_texto or TXT), "fontSize": num(18),
                                       "bold": b(True), "horizontalAlignment": s("center"), "verticalAlignment": s("Middle")}, "selector": d}]
    else:
        obj["text"] = [{"properties": {"show": b(False)}, "selector": d}]
    return {"visualType": "actionButton", "objects": obj,
            "visualContainerObjects": {
                "visualLink": [{"properties": dict({"show": b(True)}, **link)}],
                "title": [{"properties": {"show": b(False)}}],
                "background": [{"properties": {"show": b(False)}}],
                "border": [{"properties": {"show": b(False)}}]}}

def botao_nav(pid, texto):
    """Botão transparente sobre a linha do menu (o desenho está no HTML); realça ao passar o mouse."""
    return botao_acao({"type": s("PageNavigation"), "navigationSection": s(pid)})

def link_indicador(nome): return {"type": s("Bookmark"), "bookmark": s(nome)}

def filtro_geral(tab, prop, valor):
    return {"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "d", "Entity": tab, "Type": 0}],
            "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": prop}}],
                                             "Values": [[{"Literal": {"Value": "'" + valor + "'"}}]]}}}]}}}}

def filtro_geral_int(tab, prop, valor):
    return {"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "d", "Entity": tab, "Type": 0}],
            "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": prop}}],
                                             "Values": [[{"Literal": {"Value": f"{valor}L"}}]]}}}]}}}}

def slicer(campo_tab, campo, titulo, default=None, sync=None, unico=True, blocos=False, no_painel=False, default_int=None, estrito=False):
    geral = {}
    if default: geral.update(filtro_geral(campo_tab, campo, default)["properties"])
    if default_int: geral.update(filtro_geral_int(campo_tab, campo, default_int)["properties"])
    if blocos:
        geral["orientation"] = num(1)                      # horizontal = blocos
        geral["responsive"] = b(True)
    sel = {"singleSelect": b(unico)}
    if estrito: sel["strictSingleSelect"] = b(True)
    v = {"visualType": "slicer",
         "query": {"queryState": {"Values": {"projections": [proj_c(campo_tab, campo)]}}},
         "objects": {"data": [{"properties": {"mode": s("Basic" if (blocos or no_painel) else "Dropdown")}}],
                     "selection": [{"properties": sel}],
                     "header": [{"properties": {"show": b(False)}}],
                     "items": [{"properties": {"fontColor": cor(TXT), "background": cor(CARD2), "textSize": num(15),
                                               "padding": num(5)}}]},
         "visualContainerObjects": {},
         "drillFilterOtherVisuals": True}
    if no_painel:
        v["visualContainerObjects"] = {"title": [{"properties": {"show": b(False)}}],
                                       "background": [{"properties": {"show": b(False)}}],
                                       "border": [{"properties": {"show": b(False)}}]}
    else:
        v["visualContainerObjects"] = {"title": [{"properties": {"show": b(True), "text": s(titulo), "fontColor": cor(TXT2),
                                                                  "fontSize": num(13), "bold": b(True)}}],
                                       "background": [{"properties": {"show": b(True), "color": cor(CARD), "transparency": num(0)}}],
                                       "border": [{"properties": {"show": b(True), "color": cor(BORDA), "radius": num(14), "width": num(1)}}]}
    if geral: v["objects"]["general"] = [{"properties": geral}]
    if sync: v["syncGroup"] = {"groupName": sync, "fieldChanges": True, "filterChanges": True}
    return v

def eixos():
    return {"categoryAxis": [{"properties": {"labelColor": cor(TXT2), "fontSize": num(12), "showAxisTitle": b(False)}}],
            "valueAxis": [{"properties": {"labelColor": cor(TXT2), "fontSize": num(12), "gridlineColor": cor(BORDA),
                                          "showAxisTitle": b(False), "labelDisplayUnits": num(1)}}]}

def coluna_mes(titulo):
    o = eixos()
    o["legend"] = [{"properties": {"show": b(True), "position": s("Top"), "labelColor": cor(TXT), "fontSize": num(14)}}]
    o["labels"] = [{"properties": {"show": b(False)}}]
    o["dataPoint"] = [{"properties": {"fill": cor(POS)}, "selector": {"metadata": "Medidas.Quanto entrou"}},
                      {"properties": {"fill": cor(NEG)}, "selector": {"metadata": "Medidas.Quanto saiu"}}]
    return {"visualType": "clusteredColumnChart",
            "query": {"queryState": {"Category": {"projections": [proj_c("dim_calendario", "mes_ano")]},
                                     "Y": {"projections": [proj_m("Quanto entrou"), proj_m("Quanto saiu")]}},
                      "sortDefinition": {"sort": [{"field": col("dim_calendario", "mes_ano"), "direction": "Ascending"}]}},
            "objects": o, "visualContainerObjects": container(titulo), "drillFilterOtherVisuals": True}

def barras_categoria(titulo):
    o = eixos()
    o["legend"] = [{"properties": {"show": b(False)}}]
    o["labels"] = [{"properties": {"show": b(True), "color": cor(TXT), "fontSize": num(13), "labelDisplayUnits": num(1), "labelPrecision": inteiro(0)}}]
    o["valueAxis"] = [{"properties": {"show": b(False), "showAxisTitle": b(False)}}]
    o["dataPoint"] = [{"properties": {"fill": cor(CYAN)}}]
    return {"visualType": "barChart",
            "query": {"queryState": {"Category": {"projections": [dict(proj_c("dim_categoria", "categoria"), displayName="Categoria")]},
                                     "Y": {"projections": [proj_m("Quanto saiu")]},
                                     "Tooltips": {"projections": [proj_m("% do que saiu")]}},       # pop-up nativo: mostra também a fatia do total
                      "sortDefinition": {"sort": [{"field": meas("Medidas", "Quanto saiu"), "direction": "Descending"}]}},
            "objects": o, "visualContainerObjects": container(titulo), "drillFilterOtherVisuals": True}

# ------------------------------------------------------------------ páginas
SB_W, X0, LARG = 250, 274, 1620
MENU_TOP, MENU_PASSO = 168, 76

PX, PW = 1500, 420          # painel lateral (gaveta à direita)
MG = 15                     # margem interna do visual HTML Content: a caixa de conteúdo começa a 15 px de cada borda

def cabecalho(p, idx, titulo_medida, conta=False):
    """Menu lateral (HTML) + botões de navegação transparentes por cima + barra superior (título e botão Filtros)."""
    nome = PAGINAS_INFO[idx][1]
    p.add("menu", 0, 0, SB_W, 1080, html_visual(f"HTML: Menu - {nome}", "lateral"))
    p.add("menu_metas", 16, 820, 218, 238, html_visual("HTML: Menu - Progresso das metas"))
    for i, (pid, rot) in enumerate(PAGINAS_INFO):
        p.add(f"nav{i}", 8 + MG, MENU_TOP + i * MENU_PASSO + MG, 204, 62, botao_nav(pid, rot))
    p.add("titulo", X0, 4, 1180, 136, titulo_html(f"HTML: Título - {nome if idx != 2 else 'Orçamento'}"))
    larg = 420 if conta else 330
    p.add("btn_filtros", 1894 - larg, 24, larg, 82, html_visual("HTML: Botão de filtros (conta)" if conta else "HTML: Botão de filtros", "nu"))
    p.add("btn_filtros_acao", 1894 - larg + MG, 24 + MG, larg - 2 * MG, 52, botao_acao(link_indicador(p.bm_abrir), raio=16))

def painel_filtros(p, conta=False):
    """Painel de filtros: tela escurecida (clique fora fecha), gaveta em HTML, segmentações, botão de fechar e botão Pronto."""
    p.add_painel("painel_escuro", 0, 0, 1920, 1080, botao_acao(link_indicador(p.bm_fechar), fill=("#03041F", 38), hover=("#03041F", 38), raio=0))
    p.add_painel("painel_fundo", PX, 0, PW, 1080, html_visual("HTML: Painel de filtros (conta)" if conta else "HTML: Painel de filtros", "painel"))
    p.add_painel("painel_ano", PX + 30, 236, PW - 60, 60,
                 slicer("dim_calendario", "ano", "Ano", default_int=2026, sync="ano", blocos=True, no_painel=True, estrito=True))
    p.add_painel("painel_mes", PX + 30, 348, PW - 60, 196,
                 slicer("dim_calendario", "nome_mes_curto", "Mês", default="Nov", sync="mesn", blocos=True, no_painel=True, estrito=True))
    if conta:
        p.add_painel("painel_conta", PX + 30, 600, PW - 60, 252, slicer("dim_conta", "nome_conta", "Conta", unico=False, no_painel=True))
    p.add_painel("painel_fechar", PX + PW - MG - 28 - 46 - 5, MG + 32 - 5, 56, 56, botao_acao(link_indicador(p.bm_fechar), raio=28))
    p.add_painel("painel_pronto", PX + MG + 30, 918 + MG, PW - 2 * MG - 60, 64, botao_acao(link_indicador(p.bm_fechar), raio=16))

def area_guardado(titulo):
    o = eixos()
    o["legend"] = [{"properties": {"show": b(False)}}]
    o["labels"] = [{"properties": {"show": b(False)}}]
    o["dataPoint"] = [{"properties": {"fill": cor(ACC)}}]
    return {"visualType": "areaChart",
            "query": {"queryState": {"Category": {"projections": [proj_c("dim_calendario", "mes_ano")]},
                                     "Y": {"projections": [proj_m("Quanto tenho guardado")]}},
                      "sortDefinition": {"sort": [{"field": col("dim_calendario", "mes_ano"), "direction": "Ascending"}]}},
            "objects": o, "visualContainerObjects": container(titulo), "drillFilterOtherVisuals": True}

def tabela_extrato(titulo):
    cols = [("fato_lancamentos", "data"), ("fato_lancamentos", "descricao"), ("dim_categoria", "subcategoria"), ("fato_lancamentos", "valor")]
    return {"visualType": "tableEx",
            "query": {"queryState": {"Values": {"projections": [dict(proj_c(t, c, active=False), displayName=n) for (t, c), n in zip(cols, ["Data", "Descrição", "Subcategoria", "Valor"])]}},
                      "sortDefinition": {"sort": [{"field": col("fato_lancamentos", "data"), "direction": "Descending"}]}},
            "objects": {"columnHeaders": [{"properties": {"fontColor": cor(TXT2), "backColor": cor(CARD), "fontSize": num(13), "bold": b(True)}}],
                        "values": [{"properties": {"fontColor": cor(TXT), "backColor": cor(CARD), "fontColorPrimary": cor(TXT),
                                                   "backColorPrimary": cor(CARD), "fontColorSecondary": cor(TXT), "backColorSecondary": cor(CARD), "fontSize": num(13)}}],
                        "columnWidth": [{"properties": {"value": num(130)}, "selector": {"metadata": "fato_lancamentos.data"}},
                                        {"properties": {"value": num(420)}, "selector": {"metadata": "fato_lancamentos.descricao"}},
                                        {"properties": {"value": num(280)}, "selector": {"metadata": "dim_categoria.subcategoria"}},
                                        {"properties": {"value": num(170)}, "selector": {"metadata": "fato_lancamentos.valor"}}],
                        "grid": [{"properties": {"gridVertical": b(False), "gridHorizontal": b(True), "gridHorizontalColor": cor(BORDA),
                                                 "rowPadding": inteiro(4)}}]},
            "visualContainerObjects": container(titulo), "drillFilterOtherVisuals": True}

def filtros_real():
    return [filtro_in("f_real", "dim_calendario", "periodo_status", ["Realizado"])]

def pagina1():
    p = Pagina("9c3d05efe27ccee96ed5", "Visão geral")
    cabecalho(p, 0, "HTML: Título - Visão geral")
    for i, (nm, med) in enumerate([("kpi_entrou", "HTML: Quanto entrou"), ("kpi_saiu", "HTML: Quanto saiu"),
                                    ("kpi_sobrou", "HTML: Quanto sobrou"), ("kpi_guardei", "HTML: Guardei")]):
        p.add(nm, X0 + i * 410, 128, 390, 186, kpi_html(med))
    p.add("mes_a_mes", X0, 334, 1000, 372, html_visual("HTML: Mês a mês"))
    p.add("para_onde", 1294, 334, 600, 372, html_visual("HTML: Para onde foi o dinheiro"))
    p.add("onde_gastei", X0, 726, 1000, 330, barras_categoria("Onde mais gastei"))
    p.add("aviso_orcamento", 1294, 726, 600, 330, html_visual("HTML: Aviso do orçamento"))
    rk = p.nome_visual("onde_gastei")
    for alvo in ("kpi_entrou", "kpi_sobrou", "kpi_guardei", "para_onde", "aviso_orcamento", "mes_a_mes"):
        p.inter.append({"source": rk, "target": p.nome_visual(alvo), "type": "NoFilter"})
    painel_filtros(p)
    return p

def pagina2():
    p = Pagina(vid("pagina-fluxo-de-caixa"), "Fluxo de caixa")
    cabecalho(p, 1, "HTML: Título - Fluxo de caixa", conta=True)
    p.add("entra_sai", X0, 128, 1040, 400, html_visual("HTML: Mês a mês (grande)"))
    p.add("cartoes", 1334, 128, 560, 400, html_visual("HTML: Cartões"))
    p.add("fixo_variavel", X0, 548, 500, 244, html_visual("HTML: Fixo e variável"))
    p.add("previsto", X0, 812, 500, 244, html_visual("HTML: Ainda previsto"))
    p.add("extrato", 794, 548, 1100, 508, tabela_extrato("Extrato do mês"),
          filtros=filtros_real() + [filtro_in("f_tipo", "dim_categoria", "tipo", ["Receita", "Despesa"])])
    for sv in ("painel_ano", "painel_mes"):
        p.inter.append({"source": p.nome_visual(sv), "target": p.nome_visual("previsto"), "type": "NoFilter"})
    painel_filtros(p, conta=True)
    return p

def pagina3():
    p = Pagina(vid("pagina-orcamento"), "Orçamento")
    cabecalho(p, 2, "HTML: Título - Orçamento")
    p.add("kpi_orcado", X0, 128, 526, 186, kpi_html("HTML: Orçado do mês"))
    p.add("kpi_gasto", X0 + 546, 128, 526, 186, kpi_html("HTML: Gasto no orçamento"))
    p.add("kpi_estouradas", X0 + 1092, 128, 528, 186, kpi_html("HTML: Categorias estouradas"))
    p.add("por_categoria", X0, 334, LARG, 722, html_visual("HTML: Orçamento por categoria"))
    painel_filtros(p)
    return p

def pagina4():
    p = Pagina(vid("pagina-metas-e-patrimonio"), "Metas e patrimônio")
    cabecalho(p, 3, "HTML: Título - Metas e patrimônio")
    p.add("metas", X0, 128, 900, 928, html_visual("HTML: Metas"))
    p.add("kpi_guardado", 1194, 128, 700, 186, kpi_html("HTML: Quanto tenho guardado"))
    p.add("kpi_rendeu", 1194, 334, 700, 186, kpi_html("HTML: Quanto rendeu"))
    p.add("evolucao", 1194, 540, 700, 516, html_visual("HTML: Evolução do guardado"))
    painel_filtros(p)
    return p

CONSTRUTORES = {"1": pagina1, "2": pagina2, "3": pagina3, "4": pagina4}

# ------------------------------------------------------------------ tema
TEMA = {
    "name": "Dark Fintech Neon",
    "dataColors": [POS, NEG, CYAN, WARN, ACC, VIOLET, "#F472B6", "#94A3B8"],
    "background": CARD, "foreground": TXT, "tableAccent": CYAN,
    "good": POS, "bad": NEG, "neutral": WARN, "maximum": POS, "center": WARN, "minimum": NEG,
    "textClasses": {
        "label": {"fontFace": "Segoe UI", "color": TXT2, "fontSize": 12},
        "callout": {"fontFace": "Segoe UI", "color": TXT, "fontSize": 30},
        "title": {"fontFace": "Segoe UI Semibold", "color": TXT, "fontSize": 18},
        "header": {"fontFace": "Segoe UI Semibold", "color": TXT, "fontSize": 14},
    },
    "visualStyles": {
        "*": {"*": {
            "background": [{"show": True, "color": {"solid": {"color": CARD}}, "transparency": 0}],
            "border": [{"show": True, "color": {"solid": {"color": BORDA}}, "radius": 18, "width": 1}],
            "title": [{"fontColor": {"solid": {"color": TXT}}, "fontSize": 19, "alignment": "left"}],
        }},
        "page": {"*": {"background": [{"color": {"solid": {"color": BG}}, "transparency": 0}],
                       "outspace": [{"color": {"solid": {"color": BG}}, "transparency": 0}]}},
    },
}

def escrever(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

# tema registrado
escrever(os.path.join(REP, "StaticResources", "RegisteredResources", "dark-fintech.json"), TEMA)
rj = os.path.join(DEF, "report.json")
rep = json.load(open(rj, encoding="utf-8"))
rep["themeCollection"]["customTheme"] = {"name": "dark-fintech.json",
    "reportVersionAtImport": rep["themeCollection"]["baseTheme"]["reportVersionAtImport"], "type": "RegisteredResources"}
pk = [p for p in rep["resourcePackages"] if p["name"] == "RegisteredResources"]
if not pk:
    rep["resourcePackages"].append({"name": "RegisteredResources", "type": "RegisteredResources",
                                    "items": [{"name": "dark-fintech.json", "path": "dark-fintech.json", "type": "CustomTheme"}]})
escrever(rj, rep)

# páginas
pasta_pag = os.path.join(DEF, "pages")
ordem = []
PAGS_CONSTRUIDAS = []
for k in PAGINAS:
    pg = CONSTRUTORES[k]()
    PAGS_CONSTRUIDAS.append(pg)
    ordem.append(pg.pid)
    d = os.path.join(pasta_pag, pg.pid)
    if os.path.isdir(os.path.join(d, "visuals")): shutil.rmtree(os.path.join(d, "visuals"))
    page = {"$schema": PGS, "name": pg.pid, "displayName": pg.nome, "displayOption": "FitToPage", "height": 1080, "width": 1920,
            "objects": {"background": [{"properties": {"color": cor(BG), "transparency": num(0)}}]}}
    if pg.inter: page["visualInteractions"] = pg.inter
    escrever(os.path.join(d, "page.json"), page)
    for nome, vj in pg.visuais:
        escrever(os.path.join(d, "visuals", vj["name"], "visual.json"), vj)
# indicadores (bookmarks): só visibilidade do painel; "Dados" desligado para não limpar os filtros do usuário
BMS = f"{SCH}/bookmark/2.1.0/schema.json"
BMM = f"{SCH}/bookmarksMetadata/1.0.0/schema.json"
pasta_bm = os.path.join(DEF, "bookmarks")
if os.path.isdir(pasta_bm): shutil.rmtree(pasta_bm)
itens = []
for pg in PAGS_CONSTRUIDAS:
    for nome, rotulo, oculto in ((pg.bm_abrir, "Filtros aberto", False), (pg.bm_fechar, "Filtros fechado", True)):
        vc = {}
        for vn, vt in pg.painel:
            vc[vn] = {"singleVisual": dict({"visualType": vt}, **({"display": {"mode": "hidden"}} if oculto else {}))}
        bm = {"$schema": BMS, "displayName": f"{rotulo} - {pg.nome}", "name": nome,
              "options": {"targetVisualNames": [vn for vn, _ in pg.painel], "suppressData": True, "suppressActiveSection": True},
              "explorationState": {"version": "1.3", "activeSection": pg.pid, "sections": {pg.pid: {"visualContainers": vc}}}}
        escrever(os.path.join(pasta_bm, f"{nome}.bookmark.json"), bm)
        itens.append({"name": nome})
escrever(os.path.join(pasta_bm, "bookmarks.json"), {"$schema": BMM, "items": itens})
escrever(os.path.join(pasta_pag, "pages.json"), {"$schema": f"{SCH}/pagesMetadata/1.1.0/schema.json", "pageOrder": ordem, "activePageName": ordem[0]})
print("ok", ordem)
