"""Prova A4 com janela de cor completa e elementos em escala real. Usa apenas o PDF final."""

from pathlib import Path
import pymupdf as fitz

mm = 72 / 25.4


def prova(raiz):
    doc = fitz.open()
    p = doc.new_page(width=210 * mm, height=297 * mm)
    fonte = fitz.open(next(raiz.glob("*Full*R07.pdf")))

    def alvo(x, y, a, b, w, h):
        dest = fitz.Rect(x, y, x + w, y + h) * mm
        p.show_pdf_page(dest, fonte, 0, clip=fitz.Rect(a, b, a + w, b + h) * mm, keep_proportion=False)

    def txt(x, y, s, sz=8.0, bold=True, cor=(0.08, 0.17, 0.25)):
        p.insert_text((x * mm, y * mm), s, fontsize=sz, fontname="hebo" if bold else "helv", color=cor)

    def segmento(x1, y1, x2, y2):
        p.draw_line((x1 * mm, y1 * mm), (x2 * mm, y2 * mm), color=(0.18, 0.23, 0.29), width=0.45)

    verde = (0.0, 0.32, 0.28)
    txt(13, 8.9, "CAMP     /     Prova de impressão em escala real", 12.3)
    txt(154, 8.8, "HD ULTRA    /    R07    /    A4", 8.6, True, verde)
    txt(
        13,
        14,
        "Imprimir a 100% com papel, tinta e perfil da tiragem. A janela de cor mede 203,2 × 177,8 mm e começa em (3,4 mm, 18,2 mm).",
        8.15,
        False,
    )
    alvo(3.4, 18.2, 19.1, 50.8, 203.2, 177.8)
    for x in (3.4, 206.6):
        for y, s in ((18.2, -1), (196, 1)):
            segmento(x, y + s * 0.5, x, y + s * 2.7)
    txt(13, 201.6, "01    MARCADOR   /   60 × 30 mm", 8.3, True, verde)
    txt(90, 201.6, "02    BRANCO E PRETO   /   Lab D50", 8.3, True, verde)
    alvo(13, 202.5, 954, 63, 63, 31.5)
    alvo(90, 204, 400, 220, 48, 30)
    alvo(146, 204, 400, 330, 48, 30)
    txt(90, 238, "W     95,4     -0,5      2,3", 8)
    txt(146, 238, "B     24,0       0,0     -0,8", 8)
    txt(13, 239, "03    TRAMA VERTICAL   /   0,3048 mm", 8.1, True, verde)
    alvo(13, 241, 300, 420, 182, 6)
    txt(13, 252, "04    RÉGUA E DIAGONAIS   /   100 mm entre 10 e 20", 8.1, True, verde)
    txt(143, 252, "05    ZIGUE-ZAGUE   /   8,20 mm", 8.1, True, verde)
    alvo(13, 254, 85, 450, 120, 29)
    alvo(143, 256, 99, 496, 52, 27)
    txt(13, 289.5, "Uso exclusivo da gráfica. Não inserir esta prova A4 no assistente de calibração.", 9.0)
    txt(149, 289.5, "IT8    /    R220702    /    288 campos", 7.5, False)
    doc.set_metadata(
        {
            "title": "CAMP HD Ultra i3650s | Prova gráfica A4 R07",
            "subject": "Prova de bancada em escala real. Sem validação física.",
        }
    )
    doc.save(raiz / "CAMP_HD_Ultra_Prova_Grafica_A4_R07.pdf", deflate=True, garbage=3)
    doc.close()
    fonte.close()
