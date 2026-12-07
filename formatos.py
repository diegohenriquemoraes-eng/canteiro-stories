"""Desenho dos dois formatos de carrossel escolhidos pelo Diego em 07/12/2026.

5 dias por semana o formato A, "Dando nota de 0 a 10" (o que rendeu mais salvos e compartilhamentos na
conta: ~15 por mil alcançados contra ~6 do modelo de frase em 5 slides), e 2 dias o C, "Lista para salvar"
(terça e sexta). Conteúdo em docs/carrosseis_formatos.json, gerado por conteudo_formatos.py.

Cada carrossel traz "formato" ("nota" ou "lista") e "blocos": a lista de slides com o tipo de cada um.
O carrossel.py manda para cá todo carrossel que tem "formato".
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
FONTE = AQUI / "fontes" / "Inter.ttf"
AVATAR = AQUI / "fontes" / "avatar-diego.jpg"
L, A = 1080, 1350
M = 90
LARG = L - 2 * M

# Tema: identidade de 01/12/2026 (azul-noite #0A0913 e dourado fosco #C2A877).
# Para trocar o fundo, mudar TEMA para "claro": o resto do desenho acompanha.
TEMA = "escuro"
TEMAS = {
    "escuro": dict(fundo=(10, 9, 19), texto=(255, 255, 255), suave=(205, 205, 215), cinza=(150, 150, 165),
                   caixa=(24, 23, 38), balao=(34, 33, 52), apagado=(55, 54, 75),
                   ouro=(194, 168, 119), vermelho=(196, 92, 84)),
    "claro": dict(fundo=(255, 255, 255), texto=(10, 9, 19), suave=(60, 60, 75), cinza=(120, 120, 135),
                  caixa=(244, 242, 236), balao=(236, 234, 228), apagado=(215, 213, 207),
                  ouro=(166, 138, 86), vermelho=(186, 72, 64)),
}


def cor(nome: str):
    return TEMAS[TEMA][nome]


def fonte(tam: int, peso: int = 400) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTE), tam)
    try:
        f.set_variation_by_axes([min(32, max(14, tam // 2)), peso])
    except Exception:
        pass
    return f


def quebrar(d, texto: str, f, largura: int) -> list[str]:
    linhas = []
    for par in texto.split("\n"):
        linha = ""
        for p in par.split(" "):
            t = f"{linha} {p}" if linha else p
            if d.textlength(t, font=f) > largura and linha:
                linhas.append(linha)
                linha = p
            else:
                linha = t
        linhas.append(linha)
    return linhas


def escrever(d, xy, texto, tam, peso, c, largura=LARG, entre=1.3) -> float:
    f = fonte(tam, peso)
    x, y = xy
    for linha in quebrar(d, texto, f, largura):
        d.text((x, y), linha, font=f, fill=c)
        y += tam * entre
    return y


def altura(d, texto, tam, peso, largura=LARG, entre=1.3) -> float:
    return len(quebrar(d, texto, fonte(tam, peso), largura)) * tam * entre


def base():
    im = Image.new("RGB", (L, A), cor("fundo"))
    return im, ImageDraw.Draw(im)


def filete(d):
    d.rectangle([M, 96, M + 120, 106], fill=cor("ouro"))


def rodape(d, i, total):
    r = fonte(30, 500)
    d.text((M, A - 150), "@vendanaobra", font=r, fill=cor("cinza"))
    if i < total:
        n = f"{i}/{total}"
        d.text((L - M - d.textlength(n, font=r), A - 150), n, font=r, fill=cor("ouro"))


def _avatar(tam):
    f = Image.open(AVATAR).convert("RGB").resize((tam, tam), Image.LANCZOS)
    m = Image.new("L", (tam * 4, tam * 4), 0)
    ImageDraw.Draw(m).ellipse([0, 0, tam * 4, tam * 4], fill=255)
    return f, m.resize((tam, tam), Image.LANCZOS)


def capa(b):
    """Capa do modelo fixo: foto, nome, @, a frase e o destaque em dourado."""
    im, d = base()
    t, y0 = 120, 150
    f, m = _avatar(t)
    im.paste(f, (M, y0), m)
    d.text((M + t + 28, y0 + 24), "Diego Moraes", font=fonte(44, 700), fill=cor("texto"))
    d.text((M + t + 28, y0 + 76), "@vendanaobra", font=fonte(38, 400), fill=cor("cinza"))
    texto, destaque = b["texto"], b.get("destaque")
    topo, fundo = y0 + t + 70, A - 200
    tam = 58
    while True:
        h = altura(d, texto, tam, 600, entre=1.25)
        if destaque:
            h += tam * 0.6 + altura(d, destaque, tam + 6, 800, entre=1.2)
        if h <= fundo - topo or tam <= 40:
            break
        tam -= 2
    y = topo + (fundo - topo - h) / 2 - 30
    y = escrever(d, (M, y), texto, tam, 600, cor("texto"), entre=1.25)
    if destaque:
        escrever(d, (M, y + tam * 0.6), destaque, tam + 6, 800, cor("ouro"), entre=1.2)
    r = fonte(30, 500)
    d.text((M, A - 150), "arraste para o lado", font=r, fill=cor("cinza"))
    d.text((L - M, A - 135), "→", font=fonte(52, 600), fill=cor("ouro"), anchor="rm")
    return im


def nota(b, i, total):
    im, d = base()
    filete(d)
    n = int(b["nota"])
    boa = n >= 7
    x0, x1, yb = M, L - M, 190
    passo = (x1 - x0) / 10
    for k in range(11):
        cx = x0 + k * passo
        ativo = k == n
        r = 22 if ativo else 9
        c = (cor("ouro") if boa else cor("vermelho")) if ativo else cor("apagado")
        d.ellipse([cx - r, yb - r, cx + r, yb + r], fill=c)
    d.text((M, 290), "NOTA", font=fonte(40, 700), fill=cor("cinza"))
    d.text((M - 8, 330), str(n), font=fonte(230, 800), fill=cor("ouro") if boa else cor("vermelho"))
    fala = f"“{b['fala']}”" if b.get("aspas", True) else b["fala"]
    tam = 52
    while altura(d, fala, tam, 700, entre=1.25) + altura(d, b.get("comentario", ""), 44, 400) > A - 640 - 230 \
            and tam > 40:
        tam -= 2
    y = escrever(d, (M, 640), fala, tam, 700, cor("texto"), entre=1.25)
    if b.get("comentario"):
        escrever(d, (M, y + 40), b["comentario"], 44, 400, cor("suave"))
    rodape(d, i, total)
    return im


def texto(b, i, total):
    im, d = base()
    filete(d)
    tam, peso = b.get("tam", 52), b.get("peso", 500)
    while altura(d, b["texto"], tam, peso) > A - 520 and tam > 36:
        tam -= 2
    h = altura(d, b["texto"], tam, peso) + (90 if b.get("rotulo") else 0)
    y = max(200, (A - h) / 2 - 40)
    if b.get("rotulo"):
        d.text((M, y), b["rotulo"], font=fonte(34, 700), fill=cor("ouro"))
        y += 90
    escrever(d, (M, y), b["texto"], tam, peso, cor("texto"))
    rodape(d, i, total)
    return im


def item(b, i, total):
    im, d = base()
    filete(d)
    d.text((M - 6, 170), f"{int(b['num']):02d}", font=fonte(200, 800), fill=cor("ouro"))
    d.text((M, 450), b.get("rotulo1", ""), font=fonte(32, 700), fill=cor("cinza"))
    titulo = f"“{b['titulo']}”" if b.get("aspas") else b["titulo"]
    y = escrever(d, (M, 500), titulo, 60, 700, cor("texto"), entre=1.2)
    y += 60
    d.line([(M, y), (L - M, y)], fill=cor("apagado"), width=2)
    y += 50
    d.text((M, y), b.get("rotulo2", ""), font=fonte(32, 700), fill=cor("ouro"))
    escrever(d, (M, y + 56), b["texto"], 50, 500, cor("texto"))
    rodape(d, i, total)
    return im


def resumo(b, i, total):
    im, d = base()
    filete(d)
    d.text((M, 170), b.get("rotulo", "SALVE PARA CONSULTAR DEPOIS"), font=fonte(34, 700), fill=cor("ouro"))
    linhas = b["linhas"]
    alto = min(190, (A - 220 - 260) // len(linhas))
    y = 260
    for k, (tit, txt) in enumerate(linhas, 1):
        d.rounded_rectangle([M, y, L - M, y + alto - 20], radius=24, fill=cor("caixa"))
        d.text((M + 30, y + 28), f"{k:02d}", font=fonte(44, 800), fill=cor("ouro"))
        tt = tit
        ft = fonte(36, 700)
        while d.textlength(tt, font=ft) > LARG - 150 and len(tt) > 10:
            tt = tt[:-2].rstrip() + "…" if not tt.endswith("…") else tt[:-3].rstrip() + "…"
        d.text((M + 120, y + 28), tt, font=ft, fill=cor("texto"))
        escrever(d, (M + 120, y + 82), "→ " + txt, 32, 400, cor("suave"), largura=LARG - 150, entre=1.2)
        y += alto
    rodape(d, i, total)
    return im


TIPOS = {"nota": nota, "texto": texto, "item": item, "resumo": resumo}


def desenhar_todos(c: dict) -> list[Image.Image]:
    global TEMA
    TEMA = c.get("tema", "escuro")   # 07/12/2026: teste de fundo, dia sim, dia não até 21/12
    blocos = c["blocos"]
    total = len(blocos)
    out = []
    for i, b in enumerate(blocos, 1):
        out.append(capa(b) if b["tipo"] == "capa" else TIPOS[b["tipo"]](b, i, total))
    return out


def renderizar(c: dict, pasta: Path) -> list[Path]:
    pasta.mkdir(parents=True, exist_ok=True)
    arquivos = []
    for i, im in enumerate(desenhar_todos(c), 1):
        p = pasta / f"{c['dia']}-carrossel{c['n']}-{i:02d}.jpg"
        im.save(p, "JPEG", quality=92)
        arquivos.append(p)
    return arquivos
