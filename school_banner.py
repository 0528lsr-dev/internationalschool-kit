"""학교 대표 이미지(사진 대신 디자인) — 2026-12-07 사용자 요청 "3번(디자인 이미지) 해줘"
데이터/school-details.js 에 있는 학교마다 1200x630 그림을 만든다 → 출력/internationalschool/img/schools/<sn>.png
실제 사진이 아니므로 학교 로고·사진은 쓰지 않는다(저작권). 글자와 도형만.
실행: python school_banner.py  (node 대신 VS Code 내장 node 로 데이터를 JSON 으로 뽑는다)"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
NODE = r'C:/Users/love/AppData/Local/Programs/Microsoft VS Code/Code.exe'
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
raw = subprocess.run([NODE, '-e', "process.stdout.write(JSON.stringify(require('./데이터/school-details.js')))"], cwd=HERE, env=env, capture_output=True).stdout.decode('utf-8')
DET = json.loads(raw[raw.index('{'):])
schools_js = open(os.path.join(HERE, '데이터', 'intl-schools-data.js'), encoding='utf-8').read()
FONT = {k: os.path.join(HERE, 'out', f'Pretendard-{k}.otf') for k in ('Bold', 'ExtraBold', 'Medium')}
def font(k, s): return ImageFont.truetype(FONT[k], s)
OUT = os.path.join(HERE, '출력', 'internationalschool', 'img', 'schools')
os.makedirs(OUT, exist_ok=True)
W, H = 1200, 630

def school_row(sn):
    import re
    m = re.search(r'\{n:"([^"]+)", e:"([^"]+)", sn:"' + re.escape(sn) + r'", r:"([^"]+)", c:"([^"]+)"', schools_js)
    return m.groups() if m else (sn, '', '', '')

SCENE = {'채드윅송도'}   # 실제 정문을 닮게 따로 그린 학교(school_scene_*.py) — 덮어쓰지 않음
SCENE |= set(re.findall(r"^\s*'([^']+)':", open(os.path.join(HERE, '데이터', 'school-photos.js'), encoding='utf-8').read(), re.M))  # 실제 사진이 있는 학교(school_photo.py)
for sn, X in DET.items():
    if sn in SCENE: continue
    n, e, r, c = school_row(sn)
    im = Image.new('RGB', (W, H))
    px = im.load()
    a, b = (122, 31, 61), (24, 42, 84)          # 버건디 → 네이비 (사이트 색)
    for y in range(H):
        for x in range(W):
            t = (x / W) * 0.65 + (y / H) * 0.35
            px[x, y] = tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))
    d = ImageDraw.Draw(im, 'RGBA')
    # 오른쪽 학교 건물 실루엣(도형) — 사진 대신
    gx, gy = 760, 170
    d.rounded_rectangle((gx, gy + 120, gx + 380, gy + 380), 18, fill=(255, 255, 255, 34))
    d.polygon([(gx - 10, gy + 128), (gx + 190, gy + 20), (gx + 390, gy + 128)], fill=(255, 255, 255, 48))
    for i in range(4):
        for j in range(2):
            d.rounded_rectangle((gx + 36 + i * 84, gy + 160 + j * 86, gx + 86 + i * 84, gy + 220 + j * 86), 6, fill=(255, 255, 255, 60))
    d.rounded_rectangle((gx + 160, gy + 290, gx + 220, gy + 380), 8, fill=(255, 210, 160, 120))
    d.ellipse((gx + 165, gy + 52, gx + 215, gy + 102), fill=(255, 210, 160, 150))
    d.rectangle((0, H - 8, W, H), fill=(214, 170, 110, 255))
    # 글자
    d.text((70, 92), 'SCHOOL GUIDE · 국제학교튜터', font=font('Bold', 26), fill=(240, 200, 170))
    name = n
    f = font('ExtraBold', 74 if len(name) <= 10 else 60)
    d.text((70, 140), name, font=f, fill='white')
    d.text((72, 140 + f.size + 18), e.split(' (')[0] if e else '', font=font('Medium', 32), fill=(230, 220, 235))
    grade = next((v for k, v in X.get('basic', []) if any(w in k for w in ('대상', '학년'))), '')
    prog = (X.get('programs') or c or '').replace('IB 교육과정 ', 'IB ')
    chips = [x for x in [r, grade, prog if len(prog) <= 34 else c] if x]
    x0, y0 = 70, 330
    for ctext in chips[:3]:
        cf = font('Bold', 28)
        w = d.textlength(ctext, font=cf)
        d.rounded_rectangle((x0, y0, x0 + w + 44, y0 + 56), 28, fill=(255, 255, 255, 40), outline=(255, 255, 255, 120), width=2)
        d.text((x0 + 22, y0 + 11), ctext, font=cf, fill='white')
        y0 += 66
    d.text((70, H - 62), '학비 · 입학 · 위치 · 1:1 과외 안내', font=font('Bold', 28), fill=(255, 225, 190))
    p = os.path.join(OUT, f'{sn}.png')
    im.save(p, optimize=True)
    print('그림:', p)
