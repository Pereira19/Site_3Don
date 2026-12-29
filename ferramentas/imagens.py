"""Cria as versões leves (WebP de 480 e 900 px) das fotos novas em site/img. Precisa do Pillow. Só faz o que falta."""
import os
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(RAIZ, "site", "img")


def main():
    os.makedirs(os.path.join(IMG, "w"), exist_ok=True)
    n = 0
    for f in sorted(os.listdir(IMG)):
        nome, ext = os.path.splitext(f)
        if ext.lower() != ".jpg" or nome.startswith("og-"):
            continue
        origem = os.path.join(IMG, f)
        for lado, q in ((480, 78), (900, 80)):
            sai = os.path.join(IMG, "w", f"{nome}-{lado}.webp")
            if os.path.exists(sai):
                continue
            Image.open(origem).convert("RGB").resize((lado, lado), Image.LANCZOS).save(sai, quality=q, method=6)
            n += 1
    print(f"{n} imagens leves criadas")


if __name__ == "__main__":
    main()
