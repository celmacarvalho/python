import os, math, io
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader


MM_TO_PT = 72.0 / 25.4 

def mm_to_pt(mm):
    return mm * MM_TO_PT

def listar_imagens(pasta, extensoes=None):
    if extensoes is None:
        extensoes = ('.jpg', '.jpeg', '.png')
    files = [f for f in sorted(os.listdir(pasta)) if f.lower().endswith(extensoes)]
    return [os.path.join(pasta, f) for f in files]

def calcular_quadros_a4(book_w_mm, book_h_mm, margin_mm=10, gutter_mm=5, page_size=A4):
    a4_w_pt, a4_h_pt = page_size
    book_w_pt = mm_to_pt(book_w_mm)
    book_h_pt = mm_to_pt(book_h_mm)
    margin_pt = mm_to_pt(margin_mm)
    gutter_pt = mm_to_pt(gutter_mm)
    usable_w = a4_w_pt - 2*margin_pt
    usable_h = a4_h_pt - 2*margin_pt

    n_cols = int(math.floor((usable_w + gutter_pt) / (book_w_pt + gutter_pt)))
    n_rows = int(math.floor((usable_h + gutter_pt) / (book_h_pt + gutter_pt)))
    n_cols = max(1, n_cols)
    n_rows = max(1, n_rows)

    grid_w = n_cols*book_w_pt + (n_cols-1)*gutter_pt
    grid_h = n_rows*book_h_pt + (n_rows-1)*gutter_pt

    start_x = (a4_w_pt - grid_w) / 2.0
    start_y = (a4_h_pt - grid_h) / 2.0
    frames = []
    for r in range(n_rows):
        for c in range(n_cols):
            x = start_x + c * (book_w_pt + gutter_pt)
            y = start_y + (n_rows - 1 - r) * (book_h_pt + gutter_pt)
            frames.append((x, y, book_w_pt, book_h_pt))
    return frames, n_cols, n_rows, n_cols * n_rows

def draw_crop_marks(c, x, y, w, h, mark_len_mm=6):
    m = mm_to_pt(mark_len_mm)
    # bottom-left
    c.line(x, y, x + m, y)
    c.line(x, y, x, y + m)
    # bottom-right
    c.line(x + w, y, x + w - m, y)
    c.line(x + w, y, x + w, y + m)
    # top-left
    c.line(x, y + h, x + m, y + h)
    c.line(x, y + h, x, y + h - m)
    # top-right
    c.line(x + w, y + h, x + w - m, y + h)
    c.line(x + w, y + h, x + w, y + h - m)

def gerar_pdf_impressao(lista_imagens,
                        output_path='saida.pdf',
                        book_w_mm=80,
                        book_h_mm=60,
                        margin_mm=10,
                        gutter_mm=5,
                        bleed_mm=3,
                        fit_mode='contain', 
                        page_size=A4,
                        add_crop_marks=False):

    c = canvas.Canvas(output_path, pagesize=page_size)
    frames, ncols, nrows, por_folha = calcular_quadros_a4(
        book_w_mm, book_h_mm, margin_mm, gutter_mm, page_size
    )
    img_iter = iter(lista_imagens)

    while True:
        page_has_image = False

        for (x, y, w_pt, h_pt) in frames:
            try:
                img_path = next(img_iter)
            except StopIteration:
                img_path = None

            if img_path is None:
                break  # acabou as imagens → sai do loop de quadros

            page_has_image = True
            pil = Image.open(img_path).convert('RGB')
            iw_px, ih_px = pil.size

            bleed_pt = mm_to_pt(bleed_mm)
            inner_w = max(1.0, w_pt - 2*bleed_pt)
            inner_h = max(1.0, h_pt - 2*bleed_pt)

            frame_ratio = inner_w / inner_h
            img_ratio = iw_px / ih_px

            if fit_mode == 'cover':
                if img_ratio > frame_ratio:
                    new_w = int(round(frame_ratio * ih_px))
                    left = (iw_px - new_w) // 2
                    pil = pil.crop((left, 0, left + new_w, ih_px))
                else: 
                    new_h = int(round(iw_px / frame_ratio))
                    top = (ih_px - new_h) // 2
                    pil = pil.crop((0, top, iw_px, top + new_h))
                target_w = inner_w
                target_h = inner_h
                dx = x + bleed_pt
                dy = y + bleed_pt
            else:  # contain
                if img_ratio > frame_ratio:
                    target_w = inner_w
                    target_h = inner_w / img_ratio
                else: 
                    target_h = inner_h
                    target_w = inner_h * img_ratio
                dx = x + bleed_pt + (inner_w - target_w) / 2.0
                dy = y + bleed_pt + (inner_h - target_h) / 2.0

            img_reader = ImageReader(pil)
            c.drawImage(img_reader, dx, dy, target_w, target_h, mask='auto')

            if add_crop_marks:
                draw_crop_marks(c, x, y, w_pt, h_pt)

        if page_has_image:
            c.showPage()  # só fecha página se teve pelo menos 1 imagem
        else:
            break  # nenhuma imagem adicionada → acabou tudo

    c.save()
    print(f"✅ PDF salvo em {output_path}")
