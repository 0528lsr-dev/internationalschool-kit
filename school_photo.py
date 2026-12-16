"""학교 실제 사진 → 1200x630 안내 이미지 (데이터/school-photos.js). 아래 왼쪽에 학교 이름 상자, 오른쪽 아래에 사진 출처.
자유 이용 사진(CC BY·CC BY-SA)만 쓴다. 실행: python school_photo.py"""
import json, os, re, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
NODE = r'C:/Users/love/AppData/Local/Programs/Microsoft VS Code/Code.exe'
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
def load(js):
    raw = subprocess.run([NODE, '-e', f"process.stdout.write(JSON.stringify(require('./데이터/{js}')))"], cwd=HERE, env=env, capture_output=True).stdout.decode('utf-8')
    return json.loads(raw[raw.index('{'):])
PH, DET = load('school-photos.js'), load('school-details.js')
schools_js = open(os.path.join(HERE, '데이터', 'intl-schools-data.js'), encoding='utf-8').read()
F = lambda k, s: ImageFont.truetype(os.path.join(HERE, 'out', f'Pretendard-{k}.otf'), s)
W, H = 1200, 630
for sn, P in PH.items():
    m = re.search(r'\{n:"([^"]+)", e:"([^"]+)", sn:"' + re.escape(sn) + r'", r:"([^"]+)", c:"([^"]+)"', schools_js)
    n, e, r, c = m.groups() if m else (sn, '', '', '')
    im = ImageOps.exif_transpose(Image.open(os.path.join(HERE, '사진원본', P['file']))).convert('RGB')
    sc = max(W / im.width, H / im.height); im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    y0 = int((im.height - H) * P.get('focusY', 0.5)); x0 = (im.width - W) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    X = DET.get(sn, {})
    grade = next((v for k, v in X.get('basic', []) if any(w in k for w in ('대상', '학년'))), '')
    sub = ' · '.join(x for x in [r, grade, c] if x)
    f1, f2 = F('ExtraBold', 44), F('Bold', 24)
    w = max(od.textlength(n, font=f1), od.textlength(sub, font=f2)) + 56
    od.rounded_rectangle((40, H - 170, 40 + w, H - 40), 22, fill=(30, 20, 40, 190))
    od.text((66, H - 156), n, font=f1, fill='white'); od.text((68, H - 96), sub, font=f2, fill=(255, 220, 185))
    cr = f"사진: {P['author']} · {P['license']} · Wikimedia Commons"
    fc = F('Medium', 16); cw = od.textlength(cr, font=fc)
    od.rounded_rectangle((W - cw - 34, H - 36, W - 10, H - 10), 8, fill=(0, 0, 0, 120)); od.text((W - cw - 22, H - 33), cr, font=fc, fill='white')
    im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    p = os.path.join(HERE, '출력', 'internationalschool', 'img', 'schools', f'{sn}.png'); im.save(p, optimize=True); print('사진:', p)
