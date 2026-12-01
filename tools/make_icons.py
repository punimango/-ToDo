"""ぷにっとToDo のアプリアイコンと起動画面を作る。
黒地に大きな "01" と、テーマ色(RED/ORANGE)のグラデーションの点、補色の縞。
"""
import os
from PIL import Image, ImageDraw, ImageFont

RES = "android/app/src/main/res"
INK = (13, 13, 13)
PAPER = (244, 241, 234)
M1, M2, AC = (255, 57, 57), (255, 150, 59), (53, 217, 232)
FONT = "/tmp/anton.ttf"


def grad_square(w, h):
    g = Image.new("RGB", (w, h))
    px = g.load()
    for x in range(w):
        for y in range(h):
            t = min(1, max(0, (x + y * 0.5) / (w + h * 0.5)))
            px[x, y] = tuple(round(M1[i] + (M2[i] - M1[i]) * t) for i in range(3))
    return g


def mark(size, bg=True):
    """size x size の画像。bg=False なら透明地(アダプティブアイコンの前景)。"""
    S = size * 4
    im = Image.new("RGBA", (S, S), INK + (255,) if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 前景はセーフゾーン(中央66%)に収める
    scale = 0.62 if not bg else 0.78
    box = S * scale
    ox = (S - box) / 2
    oy = (S - box) / 2
    font = ImageFont.truetype(FONT, int(box * 0.78))
    tw = d.textlength("01", font=font)
    dot = box * 0.16
    total = tw + dot * 1.15
    tx = (S - total) / 2
    l, t, r, b = d.textbbox((0, 0), "01", font=font)
    gh = b - t
    ty = oy + (box * 0.86 - gh) / 2 - t
    d.text((tx, ty), "01", font=font, fill=PAPER)
    base = ty + b
    # 点(グラデ)
    bx = tx + tw + dot * 0.15
    by = base - dot
    g = grad_square(int(dot), int(dot))
    im.paste(g, (int(bx), int(by)))
    # 補色の縞(下)
    sy = base + box * 0.07
    sh = box * 0.07
    x0, x1 = ox + box * 0.05, ox + box * 0.95
    step = sh * 1.6
    x = x0
    while x < x1:
        d.polygon([(x, sy + sh), (x + step * 0.5, sy), (x + step, sy), (x + step * 0.5, sy + sh)], fill=AC + (255,))
        x += step * 1.6
    return im.resize((size, size), Image.LANCZOS)


DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
for name, k in DENS.items():
    legacy = int(48 * k)
    fg = int(108 * k)
    m = mark(legacy, bg=True)
    m.save(f"{RES}/mipmap-{name}/ic_launcher.png")
    # 丸アイコン
    mask = Image.new("L", (legacy * 4, legacy * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, legacy * 4, legacy * 4), fill=255)
    r = mark(legacy, bg=True)
    r.putalpha(mask.resize((legacy, legacy), Image.LANCZOS))
    r.save(f"{RES}/mipmap-{name}/ic_launcher_round.png")
    mark(fg, bg=False).save(f"{RES}/mipmap-{name}/ic_launcher_foreground.png")

with open(f"{RES}/values/ic_launcher_background.xml", "w") as f:
    f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#0D0D0D</color>\n</resources>\n')

# 起動画面(splash.png 全サイズ): 黒地の中央に小さめのマーク
for root, _, files in os.walk(RES):
    for fn in files:
        if fn == "splash.png":
            p = os.path.join(root, fn)
            w, h = Image.open(p).size
            sp = Image.new("RGB", (w, h), INK)
            s = int(min(w, h) * 0.32)
            sp.paste(mark(s, bg=True).convert("RGB"), ((w - s) // 2, (h - s) // 2))
            sp.save(p)

# 確認用の見本
mark(512, bg=True).save("tools/icon_preview.png")
print("icons done")
