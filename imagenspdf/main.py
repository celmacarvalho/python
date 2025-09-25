from organizador import listar_imagens, gerar_pdf_impressao

if __name__ == "__main__":
    pasta = input("Pasta com imagens (padrão 'imagens'): ") or 'imagens'
    imagens = listar_imagens(pasta)
    print(imagens)
    if not imagens:
        print("Nenhuma imagem encontrada em", pasta)
    nome_pdf = 'album.pdf'

    # parâmetros exemplo — você pode mudar!
    gerar_pdf_impressao(
        lista_imagens=imagens,
        output_path=nome_pdf,
        book_w_mm=80,       # largura do "livrinho" em mm
        book_h_mm=60,       # altura do "livrinho" em mm
        margin_mm=10,
        gutter_mm=5,
        bleed_mm=3,
        fit_mode='cover',   # pode ser 'cover' ou 'contain'
        add_crop_marks=True
    )


def main():
    pasta = r"C:\Users\celma\Pictures\Helena"
    imagens = listar_imagens(pasta)
    print(imagens)

    if not imagens:
        print("Nenhuma imagem encontrada em", pasta)
        return

    nome_pdf = 'album.pdf'

    # parâmetros exemplo — você pode mudar!
    gerar_pdf_impressao(
        lista_imagens=imagens,
        output_path=nome_pdf,
        book_w_mm=80,       # largura do "livrinho" em mm
        book_h_mm=60,       # altura do "livrinho" em mm
        margin_mm=10,
        gutter_mm=5,
        bleed_mm=3,
        fit_mode='cover',   # pode ser 'cover' ou 'contain'
        add_crop_marks=True
    )

if __name__ == "__main__":
    main()