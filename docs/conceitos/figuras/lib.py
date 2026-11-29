"""Biblioteca de figuras SVG 16:9 dos diagramas de docs/conceitos.

Fundo branco, azul dominante em três tons, amarelo só no destaque e ícones de
traço simples. Cada figura traz <title> e <desc> para leitores de tela."""
from xml.sax.saxutils import escape

TEXTO, SUB, LINHA = "#16243A", "#425466", "#5B6B82"
AZ1, AZ2, AZ3, AZCL = "#1D3FBF", "#2D6CDF", "#7FB0F0", "#EAF2FE"
AMA, AMACL = "#E3A600", "#FFF4CC"
_T = 'fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
ICONES = {
 "engrenagem": f'<circle cx="32" cy="32" r="8" {_T}/><path {_T} d="M32 12v8 M32 44v8 M12 32h8 M44 32h8 M18 18l6 6 M40 40l6 6 M46 18l-6 6 M24 40l-6 6"/>',
 "planta": f'<rect x="12" y="12" width="40" height="40" rx="3" {_T}/><path {_T} d="M12 30h22v22 M34 12v10 M22 30v-8h12"/>',
 "balanca": f'<path {_T} d="M32 12v38 M20 50h24 M14 20h36 M14 20l-6 14h12z M50 20l-6 14h12z"/>',
 "porta": f'<rect x="18" y="10" width="28" height="44" rx="2" {_T}/><circle cx="39" cy="33" r="2" fill="#FFFFFF"/>',
 "camadas": f'<path {_T} d="M32 12l22 10-22 10-22-10z M10 32l22 10 22-10 M10 42l22 10 22-10"/>',
 "pessoas": f'<circle cx="24" cy="22" r="7" {_T}/><circle cx="42" cy="24" r="6" {_T}/><path {_T} d="M10 50c0-9 6-15 14-15s14 6 14 15 M36 37c8 0 14 5 14 13"/>',
 "processo": f'<rect x="8" y="24" width="14" height="16" rx="3" {_T}/><rect x="42" y="24" width="14" height="16" rx="3" {_T}/><path {_T} d="M22 32h20 M36 27l6 5-6 5"/>',
 "banco": f'<ellipse cx="32" cy="18" rx="16" ry="6" {_T}/><path {_T} d="M16 18v28c0 3.3 7.2 6 16 6s16-2.7 16-6V18 M16 32c0 3.3 7.2 6 16 6s16-2.7 16-6"/>',
 "cronometro": f'<circle cx="32" cy="36" r="16" {_T}/><path {_T} d="M32 36v-9 M28 14h8 M32 14v6 M46 22l3-3"/>',
 "vazao": f'<path {_T} d="M10 24h40 M42 16l8 8-8 8 M54 42H14 M22 34l-8 8 8 8"/>',
 "check": f'<circle cx="32" cy="32" r="20" {_T}/><path {_T} d="M22 33l7 7 14-15"/>',
 "codigo": f'<rect x="10" y="14" width="44" height="36" rx="4" {_T}/><path {_T} d="M10 22h44 M26 30l-6 6 6 6 M38 30l6 6-6 6"/>',
 "bussola": f'<circle cx="32" cy="32" r="20" {_T}/><path {_T} d="M40 24l-5 11-11 5 5-11z"/>',
 "rede": f'<circle cx="18" cy="32" r="6" {_T}/><circle cx="46" cy="18" r="6" {_T}/><circle cx="46" cy="46" r="6" {_T}/><path {_T} d="M24 30l16-9 M24 34l16 9 M46 24v16"/>',
 "tela": f'<rect x="8" y="14" width="34" height="26" rx="3" {_T}/><path {_T} d="M18 48h14 M25 40v8"/><rect x="44" y="20" width="14" height="28" rx="3" {_T}/>',
 "portao": f'<path {_T} d="M10 20h44 M10 44h44 M14 32h36 M42 26l8 6-8 6 M22 14v36"/>',
 "escudo": f'<path {_T} d="M32 10l18 7v13c0 12-8 20-18 24-10-4-18-12-18-24V17z M24 32l6 6 11-12"/>',
 "documento": f'<path {_T} d="M20 12h18l10 10v30H20z M38 12v10h10 M26 32h16 M26 40h16"/>',
}

class Figura:
    def __init__(self, titulo, descricao, w=1600, h=900):
        self.w, self.h, self.titulo, self.descricao, self.p = w, h, titulo, descricao, []

    def _defs(self):
        return (f'<defs><linearGradient id="gaz" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{AZ2}"/><stop offset="1" stop-color="{AZ1}"/></linearGradient>'
                f'<linearGradient id="gcusto" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#CFE1FB"/><stop offset="1" stop-color="{AZ1}"/></linearGradient>'
                '<filter id="sombra" x="-10%" y="-10%" width="120%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#16243A" flood-opacity="0.12"/></filter>'
                + "".join(f'<marker id="s{n}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
                          for n, c in (("l", LINHA), ("a", AZ2), ("y", AMA)))
                + f'<style>text{{font-family:Arial,Helvetica,sans-serif}}.h{{fill:{AZ1};font-weight:700;font-size:30px}}.t{{fill:{TEXTO};font-weight:700;font-size:26px}}'
                  f'.s{{fill:{SUB};font-size:21px}}.r{{fill:{LINHA};font-style:italic;font-size:20px}}.lab{{font-weight:700;font-size:24px}}</style></defs>')

    def add(self, s): self.p.append(s)

    def texto(self, x, y, txt, cls="s", anc="start", cor=None, peso=None, tam=None):
        st = ";".join(x for x in (f"fill:{cor}" if cor else "", f"font-weight:{peso}" if peso else "", f"font-size:{tam}px" if tam else "") if x)
        self.add(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anc}"' + (f' style="{st}"' if st else "") + f'>{escape(txt)}</text>')

    def linhas(self, cx, cy, lst, cls="s", anc="middle", passo=28, **kw):
        y0 = cy - (len(lst) - 1) * passo / 2 + 8
        for i, l in enumerate(lst): self.texto(cx, y0 + i * passo, l, cls, anc, **kw)

    def cartao(self, x, y, w, h, icone, titulo, sub=(), destaque=False, cls="t"):
        borda = AMA if destaque else "#D9DEEA"; bw = 4 if destaque else 1
        self.add(f'<g filter="url(#sombra)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{AZCL}" stroke="{borda}" stroke-width="{bw}"/></g>')
        self.add(f'<rect x="{x}" y="{y}" width="84" height="{h}" rx="14" fill="url(#gaz)"/><rect x="{x+70}" y="{y}" width="14" height="{h}" fill="url(#gaz)"/>')
        self.add(f'<g transform="translate({x+10},{y+h/2-32})">{ICONES[icone]}</g>')
        if destaque: self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{AMA}" stroke-width="4"/>')
        tit = titulo if isinstance(titulo, (list, tuple)) else [titulo]
        todas = [(t, cls) for t in tit] + [(t, "s") for t in sub]
        n = len(todas); y0 = y + h / 2 - (n - 1) * 15 + 8
        for i, (t, c) in enumerate(todas): self.texto(x + 84 + (w - 84) / 2, y0 + i * 30, t, c, "middle")

    def etiqueta(self, x, y, w, h, txt, destaque=False, fundo="#FFFFFF", borda=AZ2, cls="s", cor=None, rx=12, peso=None, tam=None, bw=2.5):
        if destaque: borda, bw = AMA, 4
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fundo}" stroke="{borda}" stroke-width="{bw}"/>')
        lst = txt if isinstance(txt, (list, tuple)) else [txt]
        self.linhas(x + w / 2, y + h / 2, lst, cls, cor=cor, peso=peso, tam=tam, passo=(tam or 21) + 7)

    def fronteira(self, x, y, w, h, rotulo, cor=AZ2, tracejada=True):
        d = ' stroke-dasharray="12 7"' if tracejada else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#FFFFFF" stroke="{cor}" stroke-width="2.5"{d}/>')
        if rotulo: self.texto(x + 24, y + 36, rotulo, "lab", cor=cor)

    def seta(self, x1, y1, x2, y2, cor="l", tracejada=False, larg=2.5):
        c = {"l": LINHA, "a": AZ2, "y": AMA}[cor]; d = ' stroke-dasharray="8 6"' if tracejada else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{larg}"{d} marker-end="url(#s{cor})"/>')

    def caminho(self, d, cor="l", tracejada=False, larg=2.5, seta=True):
        c = {"l": LINHA, "a": AZ2, "y": AMA}[cor]; t = ' stroke-dasharray="9 7"' if tracejada else ""
        self.add(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{larg}"{t}' + (f' marker-end="url(#s{cor})"' if seta else "") + '/>')

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-labelledby="title desc">'
                f'<title id="title">{escape(self.titulo)}</title><desc id="desc">{escape(self.descricao)}</desc>{self._defs()}'
                f'<rect width="{self.w}" height="{self.h}" fill="#FFFFFF"/>{"".join(self.p)}</svg>\n')
