# Paleta e CSS compartilhados (estilo "fintech neon", inspirado na referência do usuário).
# Usado por gerar_medidas_html.py (DAX/HTML) e gerar_relatorio.py (PBIR).

BG, SIDE, CARD, CARD2, BORDA = "#0E1148", "#141859", "#1A1E66", "#232885", "#2E35A3"
TXT, TXT2, MUTED = "#F1F4FF", "#A9B1E8", "#858FDC"
POS, NEG, WARN, ACC, CYAN, VIOLET = "#2DFFA8", "#FF5C8D", "#FFC857", "#5B8CFF", "#22D3EE", "#B07CFF"

# degradês reutilizados (ids iguais em todos os SVGs: a definição é idêntica, então repetir é seguro)
DEFS = ("<defs>"
        "<linearGradient id='gG' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#2DFFA8'/><stop offset='1' stop-color='#22D3EE'/></linearGradient>"
        "<linearGradient id='gP' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#FF5C8D'/><stop offset='1' stop-color='#FF9E5C'/></linearGradient>"
        "<linearGradient id='gC' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#22D3EE'/><stop offset='1' stop-color='#5B8CFF'/></linearGradient>"
        "<linearGradient id='gV' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#5B8CFF'/><stop offset='1' stop-color='#B07CFF'/></linearGradient>"
        "<linearGradient id='gA' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#FFB020'/><stop offset='1' stop-color='#FFD86B'/></linearGradient>"
        "<linearGradient id='fG' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#2DFFA8' stop-opacity='.34'/><stop offset='1' stop-color='#2DFFA8' stop-opacity='0'/></linearGradient>"
        "<linearGradient id='fP' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#FF5C8D' stop-opacity='.22'/><stop offset='1' stop-color='#FF5C8D' stop-opacity='0'/></linearGradient>"
        "<linearGradient id='fV' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#8F7CFF' stop-opacity='.38'/><stop offset='1' stop-color='#8F7CFF' stop-opacity='0'/></linearGradient>"
        "</defs>")

_CSS = """
@property --n{syntax:'<integer>';inherits:false;initial-value:0}
@keyframes up{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes ring{from{stroke-dasharray:0 100}}
@keyframes growW{from{width:0}}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes pop{from{opacity:0;transform:scale(0)}to{opacity:1;transform:scale(1)}}
@keyframes ping{from{transform:scale(1);opacity:.8}to{transform:scale(3.4);opacity:0}}
@keyframes cnt{from{--n:0}to{--n:var(--t)}}
@keyframes shine{0%{transform:translateX(-130%)}55%,100%{transform:translateX(130%)}}
@keyframes pulse{0%,100%{box-shadow:0 0 0 0 rgba(255,92,141,.55)}50%{box-shadow:0 0 0 8px rgba(255,92,141,0)}}
@keyframes floaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
@keyframes glowp{0%,100%{opacity:.55}50%{opacity:1}}
*{box-sizing:border-box}
*::-webkit-scrollbar{display:none}
.card{position:relative;overflow:hidden;padding:16px 24px 0;height:calc(100% - 30px);color:%TXT%;font-family:'Segoe UI',system-ui,sans-serif;font-variant-numeric:tabular-nums;display:flex;flex-direction:column;animation:up .7s cubic-bezier(.2,.8,.2,1) both}
.lbl{font-size:16px;color:%TXT2%;font-weight:600;letter-spacing:.2px}
.hd{display:flex;align-items:center;justify-content:space-between;margin-bottom:6px}
.hd .lbl{font-size:19px;color:%TXT%}
.val{font-size:32px;font-weight:700;line-height:1.1;margin-top:4px;white-space:nowrap}
.unit{font-size:15px;font-weight:400;color:%TXT2%}
.sub{font-size:15px;color:%TXT2%;margin-top:6px;line-height:1.3}
.pos{color:%POS%}.neg{color:%NEG%}.neu{color:%TXT%}.acc{color:%CYAN%}.warn{color:%WARN%}.vio{color:%VIOLET%}
.kp{flex-direction:row;align-items:center;gap:22px;padding-top:10px;justify-content:flex-start}
.kt{min-width:0}.kt .sub{min-height:2.7em}.card>.lbl{font-size:19px;color:%TXT%}
.rw{position:relative;width:104px;height:104px;flex:none}
.rw svg{width:100%;height:100%;overflow:visible}
.rt{fill:none;stroke:rgba(255,255,255,.09);stroke-width:10}
.rf{fill:none;stroke-width:10;stroke-linecap:round;transform:rotate(-90deg);transform-origin:50% 50%;animation:ring 1.5s cubic-bezier(.2,.8,.2,1) .2s both}
.rf.g{filter:drop-shadow(0 0 5px rgba(45,255,168,.55))}.rf.p{filter:drop-shadow(0 0 5px rgba(255,92,141,.55))}.rf.c{filter:drop-shadow(0 0 5px rgba(34,211,238,.55))}.rf.v{filter:drop-shadow(0 0 5px rgba(176,124,255,.55))}.rf.w{filter:drop-shadow(0 0 5px rgba(255,200,87,.55))}
.rc{position:absolute;left:0;top:0;right:0;bottom:0;display:flex;align-items:center;justify-content:center;font-size:21px;font-weight:700}
.cnt{display:inline-block;animation:cnt 1.5s cubic-bezier(.2,.8,.2,1) .2s both;counter-reset:n var(--n)}
.cnt::after{content:counter(n) '%'}
.track{height:12px;background:rgba(255,255,255,.09);border-radius:6px;margin-top:12px;overflow:hidden;position:relative}
.fill{height:100%;border-radius:6px;position:relative;overflow:hidden;animation:growW 1.3s cubic-bezier(.2,.8,.2,1) .25s both}
.fill::after{content:'';position:absolute;left:0;top:0;right:0;bottom:0;background:linear-gradient(90deg,transparent,rgba(255,255,255,.38),transparent);animation:shine 3.2s ease-in-out 1.6s infinite}
.bg-pos{background:linear-gradient(90deg,#17C98F,#2DFFA8)}.bg-neg{background:linear-gradient(90deg,#FF5C8D,#FF9E5C)}.bg-warn{background:linear-gradient(90deg,#FFB020,#FFD86B)}.bg-acc{background:linear-gradient(90deg,#3D7BFF,#22D3EE)}
.note{margin-top:12px;font-size:16px;font-weight:600}
.stack{display:flex;height:24px;border-radius:10px;overflow:hidden;background:rgba(255,255,255,.09);margin:14px 0 12px}
.seg{height:100%;animation:growW 1.3s cubic-bezier(.2,.8,.2,1) .25s both}
.c-ess{background:%ACC%}.c-laz{background:%WARN%}.c-gua{background:%VIOLET%}.c-sob{background:%CYAN%}.c-neg{background:%NEG%}.c-pos{background:%POS%}
.leg{display:flex;align-items:center;gap:10px;font-size:16px;padding:9px 0;animation:up .6s cubic-bezier(.2,.8,.2,1) both}
.leg:nth-of-type(1){animation-delay:.15s}.leg:nth-of-type(2){animation-delay:.25s}.leg:nth-of-type(3){animation-delay:.35s}.leg:nth-of-type(4){animation-delay:.45s}
.dot{width:12px;height:12px;border-radius:6px;display:inline-block;flex:none;box-shadow:0 0 8px rgba(255,255,255,.3)}
.leg-n{flex:1;color:%TXT%;white-space:nowrap}
.leg-v{font-weight:600;min-width:98px;text-align:right;white-space:nowrap}
.leg-p{color:%TXT2%;min-width:48px;text-align:right}
.crow{margin-top:30px;animation:up .6s cubic-bezier(.2,.8,.2,1) .2s both}
.ch{display:flex;justify-content:space-between;align-items:baseline}
.cn{font-size:20px;font-weight:600}
.cv{font-size:26px;font-weight:700}.crow .track{height:14px}
.orow{display:flex;align-items:center;gap:18px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.07);animation:up .55s cubic-bezier(.2,.8,.2,1) both}
.on{width:200px;font-size:18px;font-weight:600}
.otrack{position:relative;flex:1;height:14px;background:rgba(255,255,255,.09);border-radius:7px}
.ofill{height:100%;border-radius:7px;position:relative;overflow:hidden;animation:growW 1.2s cubic-bezier(.2,.8,.2,1) .3s both}
.omark{position:absolute;top:-5px;width:3px;height:24px;background:%TXT%;border-radius:2px;box-shadow:0 0 8px rgba(255,255,255,.7)}
.ov{width:440px;font-size:18px;font-weight:600;text-align:right}
.chip{font-size:15px;font-weight:700;padding:3px 13px;border-radius:14px;white-space:nowrap}
.chip-neu{background:rgba(255,255,255,.08);color:%TXT2%}.chip-pos{background:rgba(45,255,168,.14);color:%POS%}.chip-neg{background:rgba(255,92,141,.16);color:%NEG%;animation:pulse 2.2s infinite}.chip-warn{background:rgba(255,200,87,.15);color:%WARN%}
.mrow .track{height:16px}.mrow{margin-top:64px;animation:up .6s cubic-bezier(.2,.8,.2,1) both}
.mrow:nth-of-type(2){animation-delay:.1s}.mrow:nth-of-type(3){animation-delay:.2s}.mrow:nth-of-type(4){animation-delay:.3s}.mrow:nth-of-type(5){animation-delay:.4s}
.mh{display:flex;justify-content:space-between;align-items:center}
.mn{font-size:24px;font-weight:600}
.mf{display:flex;justify-content:space-between;font-size:17px;color:%TXT2%;margin-top:10px}
.mf b{color:%TXT%}
.foot{margin-top:40px;font-size:15px;color:%MUTED%}
.ttl{flex-direction:row;align-items:center;justify-content:space-between;padding-top:0}
.ttl-a{font-size:30px;font-weight:700;color:%TXT%;letter-spacing:.2px}
.ttl-b{font-size:18px;color:%TXT2%;margin-top:2px}
.pill-off{display:inline-flex;align-items:center;gap:8px;font-size:15px;font-weight:600;color:%TXT2%;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:20px;padding:8px 16px;white-space:nowrap}
.pill i{width:9px;height:9px;border-radius:5px;background:%WARN%;display:inline-block;animation:glowp 2s infinite}
.sb{padding:0;position:relative}
.sbi{position:relative;width:100%;height:990px}
.logo{position:absolute;left:20px;top:26px;display:flex;align-items:center;gap:10px}
.lg{width:46px;height:46px;border-radius:14px;background:linear-gradient(135deg,#2DFFA8,#22D3EE 55%,#5B8CFF);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:19px;color:#0E1148;box-shadow:0 0 18px rgba(34,211,238,.55);animation:floaty 4s ease-in-out infinite}
.lt{font-size:20px;font-weight:700;white-space:nowrap}
.ls{white-space:nowrap;font-size:13px;color:%TXT2%;margin-top:1px}
.mn-t{position:absolute;left:26px;top:118px;font-size:12px;letter-spacing:2px;color:%MUTED%;font-weight:700}
.nv{position:absolute;left:8px;width:204px;height:62px;border-radius:14px;display:flex;align-items:center;gap:10px;padding:0 12px;font-size:15px;white-space:nowrap;font-weight:600;color:%TXT2%;animation:up .6s cubic-bezier(.2,.8,.2,1) both}
.nv svg{width:24px;height:24px;flex:none;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.nv.on{color:#fff;background:linear-gradient(90deg,rgba(34,211,238,.30),rgba(91,140,255,.08));box-shadow:inset 3px 0 0 %CYAN%,0 0 22px rgba(34,211,238,.18)}
.nv.on svg{stroke:%CYAN%;filter:drop-shadow(0 0 5px rgba(34,211,238,.8))}
.mini{flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:10px 12px 0;text-align:center}
.mini .rw{width:98px;height:98px}
.mini .lbl{font-size:13px;letter-spacing:.4px}
.mini .val{font-size:20px;margin-top:2px}
.chart{display:block;width:100%;height:auto;overflow:visible}
.gl{stroke:rgba(255,255,255,.08);stroke-width:1}
.gd{stroke:rgba(255,255,255,.30);stroke-width:1;stroke-dasharray:4 4}
.yl{fill:%MUTED%;font-size:13px;text-anchor:end;font-family:'Segoe UI',sans-serif}
.xl{fill:%TXT2%;font-size:13px;text-anchor:middle;font-family:'Segoe UI',sans-serif}
.xs{fill:%TXT%;font-weight:700}
.ln{fill:none;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.9s cubic-bezier(.4,0,.2,1) .25s forwards}
.ln.a{stroke:url(#gG);filter:drop-shadow(0 0 6px rgba(45,255,168,.55))}
.ln.b{stroke:url(#gP);filter:drop-shadow(0 0 6px rgba(255,92,141,.5))}
.ln.v{stroke:url(#gV);filter:drop-shadow(0 0 6px rgba(143,124,255,.6))}
.ar{opacity:0;animation:fade 1.2s ease 1s forwards}
.dt{opacity:0;stroke:%CARD%;stroke-width:1.6;transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.3,1.6,.5,1) forwards}
.dt.a{fill:%POS%}.dt.b{fill:%NEG%}.dt.v{fill:%VIOLET%}
.hl{transform-box:fill-box;transform-origin:center;animation:ping 1.9s ease-out 1.6s infinite;opacity:0}
.hl.a{fill:%POS%}.hl.b{fill:%NEG%}.hl.v{fill:%VIOLET%}
.hz{fill:transparent;pointer-events:all}
.hv,.tp{opacity:0;pointer-events:none;transition:opacity .16s ease}
.pt:hover .hv,.pt:hover .tp{opacity:1}
.hvl{stroke:rgba(255,255,255,.55);stroke-width:1.4}
.hvd{stroke:#fff;stroke-width:2}.hvd.a{fill:%POS%}.hvd.b{fill:%NEG%}.hvd.v{fill:%VIOLET%}
.tbg{fill:rgba(9,12,64,.97);stroke:rgba(34,211,238,.6);stroke-width:1.2;filter:drop-shadow(0 8px 16px rgba(0,0,0,.6))}
.th{fill:%TXT%;font-size:16px;font-weight:700;font-family:'Segoe UI',sans-serif;text-transform:capitalize}
.tl{fill:%TXT2%;font-size:14.5px;font-family:'Segoe UI',sans-serif}
.tv{fill:%TXT%;font-size:15px;font-weight:700;text-anchor:end;font-family:'Segoe UI',sans-serif}
.tv.pos{fill:%POS%}.tv.neg{fill:%NEG%}.tv.vio{fill:%VIOLET%}
.td{stroke:none}.td.a{fill:%POS%}.td.b{fill:%NEG%}.td.v{fill:%VIOLET%}
.tsep{stroke:rgba(255,255,255,.14);stroke-width:1}
.kd{position:fixed;left:0;top:0;right:0;bottom:0;z-index:5;padding:10px 22px;background:rgba(9,12,64,.99);border:1px solid rgba(34,211,238,.5);display:flex;flex-direction:column;gap:1px;opacity:0;transform:translateY(8px);pointer-events:none;transition:opacity .18s ease,transform .18s ease}
:root:has(.hk:hover) .kd,:root:has(.t1:hover) .kd.d1,:root:has(.t2:hover) .kd.d2,:root:has(.t3:hover) .kd.d3,:root:has(.t4:hover) .kd.d4{opacity:1;transform:none}
.kd-t{font-size:15px;font-weight:700;color:%CYAN%;margin-bottom:3px;letter-spacing:.2px}
.kr{display:flex;justify-content:space-between;align-items:baseline;gap:16px;font-size:14.5px;color:%TXT2%;padding:2px 0;border-bottom:1px solid rgba(255,255,255,.08)}
.kr:last-of-type{border-bottom:none}
.kr b{color:%TXT%;font-weight:600;white-space:nowrap}
.kr b.pos{color:%POS%}.kr b.neg{color:%NEG%}.kr b.vio{color:%VIOLET%}.kr b.acc{color:%CYAN%}.kr b.warn{color:%WARN%}.kr b.neu{color:%TXT%}
.kd-f{font-size:13px;color:%MUTED%;margin-top:4px}
.mini+.kd{padding:8px 10px}.mini+.kd .kd-t{font-size:13px}.mini+.kd .kr{font-size:12.5px;gap:6px}
.card:has(.hr){overflow:visible}
.hr{position:relative}.hr:hover{z-index:20}
.rb{position:absolute;right:0;top:calc(100% + 2px);width:min(440px,100%);z-index:30;padding:10px 16px;background:rgba(9,12,64,.98);border:1px solid rgba(34,211,238,.55);border-radius:12px;box-shadow:0 10px 24px rgba(0,0,0,.55);opacity:0;transform:translateY(6px);pointer-events:none;transition:opacity .16s ease,transform .16s ease}
.hr:hover>.rb{opacity:1;transform:none}
.orow:nth-last-of-type(-n+4)>.rb,.mrow:nth-last-of-type(-n+3)>.rb,.crow:last-of-type>.rb{top:auto;bottom:calc(100% + 2px)}
.leg{border-radius:8px;transition:background .15s ease}.leg:hover{background:rgba(255,255,255,.06)}
.dseg{transition:stroke-width .15s ease}.dseg:hover{stroke-width:19}
.lgd{display:flex;gap:18px;font-size:15px;color:%TXT2%}
.lgd span{display:inline-flex;align-items:center;gap:7px}
.donut{display:flex;align-items:center;gap:20px;flex:1}
.dw{position:relative;width:204px;height:204px;flex:none}
.dw svg{width:100%;height:100%;overflow:visible}
.dseg{fill:none;stroke-width:15;transform:rotate(-90deg);transform-origin:50% 50%;animation:ring 1.4s cubic-bezier(.2,.8,.2,1) .2s both}
.dc{position:absolute;left:0;top:0;right:0;bottom:0;display:flex;flex-direction:column;align-items:center;justify-content:center;pointer-events:none}
.dc b{font-size:22px}.dc span{font-size:13px;color:%TXT2%}
.dl{flex:1;min-width:0}
.gauge{display:flex;align-items:center;gap:26px}
.gauge .rw{width:132px;height:132px}
.gauge .rc{font-size:27px}
@keyframes slideR{from{opacity:0;transform:translateX(46px)}to{opacity:1;transform:none}}
.fb{padding:0;flex-direction:row;align-items:center;gap:14px;height:calc(100% - 30px);padding:0 20px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.18);border-radius:16px;box-shadow:0 0 22px rgba(34,211,238,.10)}
.fb svg{width:24px;height:24px;flex:none;fill:none;stroke:%CYAN%;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;filter:drop-shadow(0 0 5px rgba(34,211,238,.7))}
.fb-t{font-size:18px;font-weight:700;color:%TXT%}
.fb-c{display:flex;gap:8px;margin-left:auto}
.chp{font-size:14px;font-weight:600;color:%CYAN%;background:rgba(34,211,238,.13);border:1px solid rgba(34,211,238,.4);border-radius:14px;padding:4px 12px;white-space:nowrap;animation:fade .8s ease .3s both}
.pn{padding:0;position:relative}
.pni{position:relative;width:100%;height:1000px;animation:slideR .5s cubic-bezier(.2,.8,.2,1) both}
.pni::before{content:'';position:absolute;left:0;top:0;width:1px;height:1000px;background:linear-gradient(180deg,transparent,rgba(34,211,238,.7),transparent)}
.pn-h{position:absolute;left:30px;top:30px;display:flex;align-items:center;gap:14px}
.pn-ic{width:46px;height:46px;border-radius:14px;background:linear-gradient(135deg,#22D3EE,#5B8CFF);display:flex;align-items:center;justify-content:center;box-shadow:0 0 18px rgba(34,211,238,.5)}
.pn-ic svg{width:24px;height:24px;fill:none;stroke:#0E1148;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.pn-t{font-size:28px;font-weight:700}
.pn-s{font-size:14px;color:%TXT2%;margin-top:1px}
.pn-x{position:absolute;right:28px;top:32px;width:46px;height:46px;border-radius:23px;border:1px solid rgba(255,255,255,.2);display:flex;align-items:center;justify-content:center;color:%TXT%;font-size:22px;line-height:1}
.pn-l{position:absolute;left:32px;font-size:12px;letter-spacing:2px;color:%MUTED%;font-weight:700}
.pn-ok{position:absolute;left:30px;right:30px;top:918px;height:64px;border-radius:16px;background:linear-gradient(135deg,#22D3EE,#5B8CFF);color:#0E1148;font-size:19px;font-weight:700;display:flex;align-items:center;justify-content:center;box-shadow:0 0 22px rgba(34,211,238,.45)}
.pn-v{position:absolute;left:32px;right:32px;height:62px;border-radius:14px;background:rgba(34,211,238,.10);border:1px solid rgba(34,211,238,.35);padding:8px 16px;display:flex;flex-direction:column;justify-content:center}
.pn-v span{font-size:11px;letter-spacing:1.5px;color:%CYAN%;font-weight:700}
.pn-v b{font-size:17px;color:%TXT%;font-weight:600}
.pn-f{position:absolute;left:32px;right:32px;font-size:14px;color:%TXT2%;line-height:1.4;padding:12px 14px;border-radius:12px;background:rgba(255,255,255,.05)}
"""

def css():
    t = _CSS
    for k, v in dict(TXT=TXT, TXT2=TXT2, MUTED=MUTED, POS=POS, NEG=NEG, WARN=WARN, ACC=ACC, CYAN=CYAN, VIOLET=VIOLET, CARD=CARD).items():
        t = t.replace(f"%{k}%", v)
    return "".join(l.strip() for l in t.strip().splitlines())
