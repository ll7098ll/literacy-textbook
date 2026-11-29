# -*- coding: utf-8 -*-
"""교정용 PDF를 펼침면 PNG로 뽑는다:  python book/tools/preview_pdf.py <교정용.pdf> <출력 폴더> [dpi]"""
import sys
import pymupdf

src, out_dir = sys.argv[1], sys.argv[2]
dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 110
doc = pymupdf.open(src)
w, h = doc[0].rect.width, doc[0].rect.height
doc[0].get_pixmap(dpi=dpi).save(f"{out_dir}/spread_01.png")
for a in range(1, len(doc), 2):          # 짝수 쪽(왼쪽) + 홀수 쪽(오른쪽)
    out = pymupdf.open()
    pg = out.new_page(width=w * 2, height=h)
    pg.show_pdf_page(pymupdf.Rect(0, 0, w, h), doc, a)
    if a + 1 < len(doc):
        pg.show_pdf_page(pymupdf.Rect(w, 0, 2 * w, h), doc, a + 1)
    pg.get_pixmap(dpi=dpi).save(f"{out_dir}/spread_{a + 1:02d}.png")
print(len(doc), "쪽")
