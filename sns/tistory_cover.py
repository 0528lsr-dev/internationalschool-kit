"""티스토리 대표 이미지 (2026-12-08 사용자: 글 맨 위 배경에 카드 큰 글씨가 흐리게 보여 지저분함)
스킨이 대표 이미지를 가로로 잘라 제목 뒤에 깔기 때문에, 글씨·그림 없이 색·무늬만 있는 1600x900 그림을 만든다."""
import os, random
from PIL import Image, ImageDraw, ImageFilter
import blog_cards, style


def make(category, title, out_path):
    pal_i = next((p for k, p in blog_cards.GILJABI_PALS if k in (category or '')), 4)
    P = blog_cards.BLUE_PAL if pal_i == 'blue' else style.PALETTES[pal_i]
    W, H = 1600, 900
    rnd = random.Random(title)            # 글마다 무늬 위치가 다르게
    dark, acc, soft = P['dark'], P['accent'], P['soft']
    im = Image.new('RGB', (W, H), dark)
    d = ImageDraw.Draw(im)
    for y in range(H):                    # 위→아래 살짝 밝아지는 그라데이션
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(c * (1 - 0.25 * t) + 255 * 0.08 * t) for c in dark))
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for _ in range(7):                    # 흐린 동그라미
        r = rnd.randint(120, 320)
        x, y = rnd.randint(-100, W + 100), rnd.randint(-100, H + 100)
        col = acc if rnd.random() < 0.4 else soft
        g.ellipse((x - r, y - r, x + r, y + r), fill=col + (rnd.randint(28, 60),))
    glow = glow.filter(ImageFilter.GaussianBlur(40))
    im = Image.alpha_composite(im.convert('RGBA'), glow)
    # 책 그림은 뺐다(12-08: 화면 폭에 따라 잘려 윗부분만 보임) — 어디를 잘라도 괜찮게 색·무늬만
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.convert('RGB').save(out_path, quality=90)
    return out_path
