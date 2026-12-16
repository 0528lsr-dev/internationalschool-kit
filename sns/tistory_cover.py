"""티스토리 대표 이미지 1600x900 (2026-12-08 처음, 12-16 다시 — 사용자: "매 글마다 대표이미지 규격에 맞게")
스킨이 대표 이미지를 두 군데에 쓴다:
 - 글 맨 위 배경: 그림의 '가운데 가로 띠'(대략 세로 200~700px)를 크게 키워 흐리게 깐다 → 여기엔 글씨를 두지 않는다.
 - 검색 결과·목록 썸네일: 그림의 '가운데 네모'(가로 350~1250px)를 잘라 쓴다 → 제목은 이 네모 안, 띠 아래(720px~)에.
그래서 위쪽에 블로그 이름, 아래쪽에 제목, 가운데는 색·무늬만."""
import os, random
from PIL import Image, ImageDraw, ImageFilter
import blog_cards, style

W, H = 1600, 900
SAFE_X0, SAFE_X1 = 380, 1220          # 정사각 썸네일에 보이는 가로 범위(여유 포함)


def make(category, title, out_path):
    pal_i = next((p for k, p in blog_cards.GILJABI_PALS if k in (category or '')), 4)
    P = blog_cards.BLUE_PAL if pal_i == 'blue' else style.PALETTES[pal_i]
    rnd = random.Random(title)
    dark, acc, soft = P['dark'], P['accent'], P['soft']
    im = Image.new('RGB', (W, H), dark)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(c * (1 - 0.2 * t)) for c in dark))
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for _ in range(6):
        r = rnd.randint(140, 300)
        x, y = rnd.randint(-100, W + 100), rnd.randint(200, 700)
        g.ellipse((x - r, y - r, x + r, y + r), fill=(acc if rnd.random() < 0.35 else soft) + (rnd.randint(25, 50),))
    im = Image.alpha_composite(im.convert('RGBA'), glow.filter(ImageFilter.GaussianBlur(45))).convert('RGB')
    d = ImageDraw.Draw(im)

    import re
    cat = re.sub(r'^[^0-9A-Za-z가-힣]+', '', (category or '').split('>')[-1].strip())   # 이모지는 글꼴에 없어 네모로 깨짐
    # 위: 블로그 이름·카테고리 띠 + 무료 테스트수업·전화번호 (12-16 사용자: "무료수업이랑 번호 넣어줘")
    f = blog_cards.font('Bold', 30)
    top = '공부 길잡이' + (f'  ·  {cat}' if cat else '')
    tw = d.textlength(top, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 24, 36, (W + tw) / 2 + 24, 88), 26, fill=soft)
    d.text(((W - tw) / 2, 44), top, font=f, fill=dark)
    # 문구는 사용자가 정한 그대로 '무료 테스트수업' + 번호, 정사각 썸네일 폭(840px) 안에 들어가게 글씨 크기를 맞춘다
    t1, t2 = '무료 테스트수업', '   010-5577-3067'
    for size in (54, 50, 46, 42):
        fo = blog_cards.font('ExtraBold', size)
        w1, w2 = d.textlength(t1, font=fo), d.textlength(t2, font=fo)
        if w1 + w2 <= SAFE_X1 - SAFE_X0 - 20:
            break
    x = (W - w1 - w2) / 2
    d.text((x, 112), t1, font=fo, fill=acc)
    d.text((x + w1, 112), t2, font=fo, fill='white')

    # 아래: 제목 (띠 아래, 정사각 안) — 2줄까지, 길면 글씨를 줄인다
    for size in (72, 64, 56, 50):
        f = blog_cards.font('ExtraBold', size)
        lines = blog_cards.wrap(d, title, f, SAFE_X1 - SAFE_X0)
        if len(lines) <= 2:
            break
    lines = lines[:2]
    y = H - 60 - len(lines) * int(f.size * 1.25)
    d.rectangle((0, y - 40, W, H), fill=dark)
    for ln in lines:
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill='white')
        y += int(f.size * 1.25)
    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
    im.save(out_path, quality=90)
    return out_path
