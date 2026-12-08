"""채드윅 송도 정문 그림 (2026-12-07 사용자: "진짜 사진이랑 최대한 비슷했으면") — 사진을 복사하지 않고 도형으로 직접 그린 일러스트.
회색 콘크리트 액자형 정문 + CHADWICK INTERNATIONAL 글자, 뒤 청록·주황 가로 루버 건물, 아파트, 파란 하늘, 계단·울타리.
→ 출력/internationalschool/img/schools/채드윅송도.png (school_banner.py 가 만든 그림을 덮어씀)"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda k, s: ImageFont.truetype(os.path.join(HERE, 'out', f'Pretendard-{k}.otf'), s)
W, H = 1200, 630
im = Image.new('RGB', (W, H))
px = im.load()
# 하늘
for y in range(H):
    t = y / H
    c = (int(70 + 120 * t), int(140 + 85 * t), int(215 + 30 * t))
    for x in range(W):
        px[x, y] = c
d = ImageDraw.Draw(im, 'RGBA')
# 구름
cl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cl)
for (x, y, r) in [(180, 70, 46), (240, 60, 60), (310, 78, 44), (620, 40, 38), (680, 30, 52), (740, 48, 36), (980, 90, 40), (1040, 80, 55)]:
    cd.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(255, 255, 255, 170))
im.paste(cl.filter(ImageFilter.GaussianBlur(6)), (0, 0), cl.filter(ImageFilter.GaussianBlur(6)))
d = ImageDraw.Draw(im, 'RGBA')
# 뒤 아파트(회색 고층)
for (x, w, h) in [(330, 90, 330), (440, 70, 300), (520, 100, 360), (960, 90, 340), (1060, 110, 300)]:
    d.rectangle((x, H - 200 - h, x + w, H - 200), fill=(150, 160, 175))
    for yy in range(H - 200 - h + 14, H - 205, 22):
        d.line((x + 8, yy, x + w - 8, yy), fill=(170, 180, 195), width=6)
# 뒤 학교 건물 — 청록·주황 가로 루버(채드윅 특징)
bx0, bx1, by0, by1 = 150, 1150, 300, 470
d.rectangle((bx0, by0, bx1, by1), fill=(120, 110, 100))
for i, yy in enumerate(range(by0 + 6, by1, 14)):
    for k, xx in enumerate(range(bx0, bx1, 120)):
        col = (40, 150, 150) if (k + (i // 3)) % 3 == 0 else (190, 110, 60) if (k + i // 3) % 3 == 1 else (165, 95, 55)
        d.rectangle((xx + 4, yy, xx + 116, yy + 9), fill=col)
# 나무
for (x, y, r) in [(140, 380, 70), (1120, 370, 80), (90, 430, 60)]:
    d.ellipse((x - r, y - r, x + r, y + r), fill=(70, 130, 70))
# 땅·계단
d.rectangle((0, 470, W, H), fill=(196, 196, 192))
for i in range(5):
    d.rectangle((0, 470 + i * 26, W, 470 + i * 26 + 4), fill=(170, 170, 166))
# 검은 울타리
for xx in range(160, 1150, 14):
    d.rectangle((xx, 400, xx + 6, 470), fill=(60, 62, 66))
d.rectangle((150, 400, 1150, 406), fill=(60, 62, 66))
# 콘크리트 액자형 정문 (앞, 큼)
gx0, gy0, gx1, gy1 = 40, 130, 760, 560
conc = (178, 176, 170)
d.rectangle((gx0, gy0, gx1, gy0 + 120), fill=conc)            # 윗 보
d.rectangle((gx0, gy0, gx0 + 70, gy1), fill=conc)             # 왼 기둥
d.rectangle((gx1 - 60, gy0, gx1, gy1), fill=(160, 158, 152))  # 오른 기둥(그늘)
# 콘크리트 결(폼타이 구멍)
for yy in range(gy0 + 20, gy0 + 120, 40):
    for xx in range(gx0 + 30, gx1, 90):
        d.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), fill=(150, 148, 142))
# 정문 글자
d.text((gx0 + 120, gy0 + 22), '채드윅송도국제학교', font=F('Bold', 22), fill=(60, 60, 64))
d.text((gx0 + 120, gy0 + 52), 'CHADWICK INTERNATIONAL', font=F('ExtraBold', 46), fill=(45, 50, 70))
# 정문 아래 그림자
d.polygon([(gx0 + 70, gy1), (gx1 - 60, gy1), (gx1 + 20, H), (gx0 + 90, H)], fill=(0, 0, 0, 30))
# 왼쪽 아래 글 상자
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
od.rounded_rectangle((40, 470, 700, 600), 22, fill=(30, 20, 40, 190))
im.paste(ov, (0, 0), ov)
d = ImageDraw.Draw(im, 'RGBA')
d.text((66, 486), '채드윅 송도국제학교', font=F('ExtraBold', 44), fill='white')
d.text((68, 546), '인천 송도 · Pre-K ~ G12 · IB PYP·MYP·DP·CP', font=F('Bold', 24), fill=(255, 220, 185))
d.text((W - 300, H - 34), '일러스트 · 국제학교튜터', font=F('Medium', 18), fill=(80, 80, 85))
p = os.path.join(HERE, '출력', 'internationalschool', 'img', 'schools', '채드윅송도.png')
im.save(p, optimize=True)
print('그림:', p)
