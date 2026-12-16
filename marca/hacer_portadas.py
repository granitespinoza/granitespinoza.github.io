"""Genera la tarjeta para compartir (og.jpg) y las portadas de marca de Granit.

Uso: uv run --no-project --with pillow python -I marca/hacer_portadas.py   (desde la raíz del sitio)
Salidas: img/og.jpg (1200x630) y marca/portada_linkedin.jpg, portada_facebook.jpg, banner_youtube.jpg
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

R = pathlib.Path(__file__).resolve().parents[1]
FUENTE = R / "marca" / "fuentes" / "Archivo.ttf"
FOTO = R / "img" / "granit.jpg"
FOTO_NASA = R / "img" / "granit-nasa.jpg"  # sobre fondo azul: el polo azul combina (Granit, 2026-12-09)

COBALTO = (22, 66, 181)
PAPEL = (244, 247, 255)
SUAVE = (201, 215, 255)
SENAL = (255, 207, 63)
TINTA = (10, 31, 92)


def fuente(tam, peso=800, ancho=118):
    f = ImageFont.truetype(str(FUENTE), tam)
    f.set_variation_by_axes([peso, ancho])
    return f


def plano(w, h):
    """Fondo cobalto con cuadrícula de plano: fina cada 24 px y mayor cada 120 px."""
    im = Image.new("RGB", (w, h), COBALTO)
    capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for paso, alfa in ((24, 20), (120, 56)):
        for x in range(0, w, paso):
            d.line([(x, 0), (x, h)], fill=(196, 214, 255, alfa), width=1)
        for y in range(0, h, paso):
            d.line([(0, y), (w, y)], fill=(196, 214, 255, alfa), width=1)
    im.paste(capa, (0, 0), capa)
    return im


def foto_circular(diam, borde=8, foto=FOTO):
    f = ImageOps.fit(Image.open(foto).convert("RGB"), (diam, diam))
    mascara = Image.new("L", (diam, diam), 0)
    ImageDraw.Draw(mascara).ellipse((0, 0, diam, diam), fill=255)
    lienzo = Image.new("RGBA", (diam + 2 * borde, diam + 2 * borde), (0, 0, 0, 0))
    ImageDraw.Draw(lienzo).ellipse((0, 0, diam + 2 * borde - 1, diam + 2 * borde - 1), fill=PAPEL)
    lienzo.paste(f, (borde, borde), mascara)
    return lienzo


def logo(d, x, y, lado):
    """Monograma GE: cuadro cobalto con borde punteado y punto amarillo."""
    d.rounded_rectangle((x, y, x + lado, y + lado), radius=lado // 4, fill=(12, 44, 122), outline=PAPEL, width=2)
    f = fuente(int(lado * 0.42), 820, 110)
    d.text((x + lado / 2, y + lado / 2 + 1), "GE", font=f, fill=PAPEL, anchor="mm")
    r = lado // 12
    d.ellipse((x + lado - 3.2 * r, y + 1.2 * r, x + lado - 1.2 * r, y + 3.2 * r), fill=SENAL)


def chips(d, x, y, textos, tam, alinear="izq", sep=14):
    f = fuente(tam, 640, 104)
    medidas = [d.textlength(t, font=f) + tam * 1.2 for t in textos]
    total = sum(medidas) + sep * (len(textos) - 1)
    if alinear == "der":
        x -= total
    elif alinear == "centro":
        x -= total / 2
    for t, m in zip(textos, medidas):
        d.rounded_rectangle((x, y, x + m, y + tam * 1.9), radius=tam, fill=PAPEL)
        d.text((x + m / 2, y + tam * 0.95), t, font=f, fill=TINTA, anchor="mm")
        x += m + sep


def nodos(d, cajas, color=(244, 247, 255, 110)):
    """Cajas tipo diagrama C4 unidas con líneas punteadas, como decoración discreta."""
    for (x1, y1, x2, y2) in cajas:
        d.rounded_rectangle((x1, y1, x2, y2), radius=10, outline=color, width=2)
    for a, b in zip(cajas, cajas[1:]):
        xa, ya = (a[0] + a[2]) / 2, a[3]
        xb, yb = (b[0] + b[2]) / 2, b[1]
        pasos = 14
        for i in range(0, pasos, 2):
            t0, t1 = i / pasos, (i + 1) / pasos
            d.line([(xa + (xb - xa) * t0, ya + (yb - ya) * t0), (xa + (xb - xa) * t1, ya + (yb - ya) * t1)], fill=color, width=2)


def og():
    """Compila tarjetas de enlace y los iconos a partir de la identidad del sitio."""
    for lado in (96, 180):
        icono = Image.new("RGB", (lado, lado), COBALTO)
        logo(ImageDraw.Draw(icono), 0, 0, lado - 1)
        icono.save(R / "img" / f"ge-{lado}.png")
    tarjetas = {
        "granit": ("Granit", "Espinoza Salazar", "Desarrollo de software", "Software engineer"),
        "astravital": ("ASTRAVITAL", "NASA Space Apps 2026", "Salud sin conexión", "Offline health companion"),
        "psicogni": ("Psicogni", "Software clínico", "Historia clínica digital", "Digital health records"),
        "qolqe-wallet-qa": ("Qolqe Wallet", "QA", "Pruebas de web y API", "Web and API testing"),
        "agent-relay": ("Agent Relay", "Claude Code + ChatGPT", "Coordinación de agentes", "Agent coordination"),
        "services": ("Billing", "Payments & APIs", "", "Software services"),
    }
    foto = foto_circular(330, 8, FOTO_NASA)
    for slug, (titulo, segundo, es, en) in tarjetas.items():
        for lang, tema in (("es", es), ("en", en)):
            if not tema:
                continue
            im = plano(1200, 630)
            d = ImageDraw.Draw(im, "RGBA")
            logo(d, 64, 58, 66)
            perfil = slug == "granit"
            firma = "Lima, Perú" if lang == "es" else "Lima, Peru"
            if not perfil:
                firma = "Granit Espinoza Salazar"
            d.text((152, 92), firma, font=fuente(30, 650, 104), fill=PAPEL, anchor="lm")
            subtitulo = "Clinical software" if lang == "en" and slug == "psicogni" else segundo
            for texto, y, tam, color in [(titulo, 232, 102, PAPEL), (subtitulo, 332, 72, SUAVE), (tema, 444, 43, SENAL)]:
                while d.textlength(texto, font=fuente(tam, 800, 108)) > 700:
                    tam -= 1
                d.text((64, y), texto, font=fuente(tam, 800, 108), fill=color, anchor="lm")
            im.paste(foto, (790, 142), foto)
            d.line((64, 518, 1136, 518), fill=(244, 247, 255, 100), width=2)
            d.text((64, 560), "granitespinoza.github.io", font=fuente(28, 650, 104), fill=PAPEL, anchor="lm")
            d.text((1136, 560), "+51 900 585 116", font=fuente(28, 650, 104), fill=PAPEL, anchor="rm")
            im.save(R / "img" / f"{slug}-{lang}.jpg", quality=89, optimize=True)


def linkedin():
    w, h = 1584, 396
    im = plano(w, h)
    d = ImageDraw.Draw(im, "RGBA")
    nodos(d, [(120, 40, 290, 100), (210, 170, 380, 230), (90, 300, 260, 360)])
    x = w - 72
    d.text((x, 70), "Software architecture, backend and testing", font=fuente(50, 800, 110), fill=PAPEL, anchor="ra")
    d.text((x, 142), "for startups in the US, Canada and Europe", font=fuente(36, 600, 104), fill=SUAVE, anchor="ra")
    chips(d, x, 214, ["NestJS", "Node.js", "PostgreSQL", "React", "Cypress", "Docker", "AWS"], 22, "der")
    d.text((x, 318), "granitespinoza.github.io", font=fuente(32, 700, 106), fill=SENAL, anchor="ra")
    im.save(R / "marca" / "portada_linkedin.jpg", quality=92)


def facebook():
    w, h = 1640, 624
    im = plano(w, h)
    d = ImageDraw.Draw(im, "RGBA")
    nodos(d, [(40, 70, 210, 130), (70, 270, 240, 330), (30, 470, 200, 530)])
    nodos(d, [(1430, 70, 1600, 130), (1400, 270, 1570, 330), (1440, 470, 1610, 530)])
    c = w / 2
    d.text((c, 170), "Granit Espinoza Salazar", font=fuente(76), fill=PAPEL, anchor="ma")
    d.text((c, 278), "Software engineer: arquitectura de software, backend y pruebas", font=fuente(31, 600, 100), fill=SUAVE, anchor="ma")
    chips(d, c, 352, ["Wellnet", "CTO @ Psicogni", "UTEC", "NASA Space Apps 2026"], 24, "centro")
    d.text((c, 450), "granitespinoza.github.io", font=fuente(36, 700, 106), fill=SENAL, anchor="ma")
    im.save(R / "marca" / "portada_facebook.jpg", quality=92)


def youtube():
    w, h = 2560, 1440
    im = plano(w, h)
    d = ImageDraw.Draw(im, "RGBA")
    c = w / 2
    nodos(d, [(120, 560, 360, 630), (200, 700, 440, 770), (100, 840, 340, 910)])
    nodos(d, [(2200, 560, 2440, 630), (2120, 700, 2360, 770), (2220, 840, 2460, 910)])
    logo(d, int(c - 48), 520, 96)
    d.text((c, 640), "Granit Espinoza Salazar", font=fuente(92), fill=PAPEL, anchor="ma")
    d.text((c, 760), "Software architecture, backend and testing for startups", font=fuente(44, 600, 104), fill=SUAVE, anchor="ma")
    d.text((c, 840), "granitespinoza.github.io", font=fuente(40, 700, 106), fill=SENAL, anchor="ma")
    im.save(R / "marca" / "banner_youtube.jpg", quality=92)


if __name__ == "__main__":
    import sys
    og()
    if "--web" not in sys.argv:
        linkedin()
        facebook()
        youtube()
