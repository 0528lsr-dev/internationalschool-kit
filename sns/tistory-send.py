"""티스토리 공부 길잡이 블로그 초안 → 텔레그램 (2026-12-07)
- 13시·15:10 루틴이 네이버 초안과 함께 sns/tistory/<날짜>-a.md / -b.md 를 쓴다(규칙 sns/TISTORY_RULES.md).
- push 되면 blog-telegram.yml 이 이 스크립트로 네이버 글과 따로 보낸다.
- 본문은 티스토리 글쓰기 기본모드에 그대로 붙여넣는 일반 글로 보낸다(12-08 HTML→일반 글, 소제목은 ■).
- 네이버 초안과 제목·태그·문장이 겹치면 ⚠ 로 알린다(네이버 유사문서 방지)."""
import html, json, os, re, sys, urllib.parse, urllib.request

TG = os.environ['TG_TOKEN']
# 티스토리 글은 전용 방(TG_TISTORY_CHAT, 2026-12-07 사용자 "방 따로") — 아직 없으면 SNS 콘텐츠 방
CHAT = os.environ.get('TG_TISTORY_CHAT') or os.environ.get('TG_CHAT') or '-5447586522'
path = os.environ['BLOG_FILE']
name = os.path.basename(path)[:-3]          # 2026-12-07-a
day, kind = name[:10], name[11:]
BLOG_ID = '티스토리 · 공부 길잡이'


def parse(p):
    t = open(p, encoding='utf-8').read().strip()
    title = re.match(r'#\s*(.+)', t).group(1).strip()
    lines = re.sub(r'^#.*\n', '', t, count=1).strip().splitlines()
    cat = ''
    if lines and lines[0].startswith('카테고리:'):
        cat = lines[0].split(':', 1)[1].strip()
        lines = lines[1:]
    tags = []
    if lines and lines[-1].startswith('태그:'):
        tags = [x.strip() for x in lines[-1].split(':', 1)[1].split(',') if x.strip()]
        lines = lines[:-1]
    return title, cat, '\n'.join(lines).strip(), tags


title, category, body, tags = parse(path)

# ── 경고 ──
warn = []
if len(title) > 25:
    warn.append(f'⚠ 제목이 {len(title)}자예요. 25자 안으로 줄여서 올려 주세요.')
if '말트임' in body + title or 'seochoedu' in body:
    warn.append('⚠ "말트임"/seochoedu 가 들어 있어요. 빼고 올려 주세요.')
    body = re.sub(r'https?://(www\.)?seochoedu\.co\.kr[^\s)]*', 'https://internationalschool.kr/contact.html', body)
CATS = ['📢 공지·모집', '🏫 국제학교', '👩‍👧 국제학교 학부모 영어', '✈️ 유학·캠프', '📚 중고등 내신·수능',
        *[f'📚 중고등 내신·수능 > {s}' for s in ('📐 수학', '🔤 영어', '📖 국어', '🔬 과학', '🌏 사회', '🎓 입시정보')]]
full = next((c for c in CATS if category and c.endswith('> ' + category)), '')
category = full or category
if category not in CATS:
    warn.append(f'⚠ 카테고리 "{category or "없음"}" 는 티스토리 목록에 없어요. 가장 가까운 걸 골라 주세요.')
# 같은 날 네이버 초안과 비교
naver = {'a': f'sns/blog/{day}.md', 'b': f'sns/blog_teacher4u/{day}.md'}.get(kind, '')
if naver and os.path.exists(naver):
    n_title, _, n_body, n_tags = parse(naver)
    if n_title.replace(' ', '') == title.replace(' ', ''):
        warn.append('⚠ 네이버 글과 제목이 같아요. 다르게 바꿔서 올려 주세요.')
    same = sorted(set(t.replace(' ', '') for t in tags) & set(t.replace(' ', '') for t in n_tags))
    if same:
        warn.append('⚠ 네이버 글과 같은 태그: ' + ', '.join(same) + ' — 빼거나 바꿔 주세요.')
    sent = lambda s: {x.strip() for x in re.split(r'[.!?\n]', re.sub(r'\s+', ' ', s)) if len(x.strip()) >= 25}
    dup = sent(body) & sent(n_body) - {'안녕하세요, 공부 길잡이입니다 :)'}
    if len(dup) >= 2:
        warn.append(f'⚠ 네이버 글과 똑같은 문장이 {len(dup)}개 있어요(유사문서 위험).')


# ── 마크다운 → 티스토리 HTML ──
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(https?://[^\s<)]+)', r'<a href="\1" target="_blank">\1</a>', s)
    return s


def to_html(md):
    out = []
    for block in re.split(r'\n\s*\n', md):
        ls = [l.rstrip() for l in block.strip().splitlines() if l.strip()]
        if not ls:
            continue
        if ls[0].startswith('### '):
            out.append(f'<h3>{inline(ls[0][4:])}</h3>'); ls = ls[1:]
        elif ls[0].startswith('## '):
            out.append(f'<h2>{inline(ls[0][3:])}</h2>'); ls = ls[1:]
        if not ls:
            continue
        if all(l.lstrip().startswith('|') for l in ls):           # 표
            rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in ls if not re.match(r'^\s*\|[\s:|-]+\|\s*$', l)]
            t = '<table style="border-collapse:collapse;width:100%" border="1">'
            for i, r in enumerate(rows):
                tag = 'th' if i == 0 else 'td'
                t += '<tr>' + ''.join(f'<{tag} style="padding:6px">{inline(c)}</{tag}>' for c in r) + '</tr>'
            out.append(t + '</table>')
        elif all(re.match(r'^\s*([-·*]|\d+[.)])\s', l) for l in ls):  # 목록
            ordered = re.match(r'^\s*\d+[.)]\s', ls[0])
            items = ''.join(f'<li>{inline(re.sub(r"^\s*([-·*]|\d+[.)])\s+", "", l))}</li>' for l in ls)
            out.append(f'<ol>{items}</ol>' if ordered else f'<ul>{items}</ul>')
        else:
            out.append('<p>' + '<br>'.join(inline(l) for l in ls) + '</p>')
    return '\n'.join(out)


# 2026-12-08 사용자: "중간중간 알파벳 같은 게 왜 있어?" — HTML 코드가 헷갈려서 일반 글(기본모드에 그대로 붙여넣기)로 보낸다
def to_plain(md):
    out = []
    for block in re.split(r'\n\s*\n', md):
        ls = [l.rstrip() for l in block.strip().splitlines() if l.strip()]
        if not ls:
            continue
        res = []
        for l in ls:
            if re.match(r'^\s*\|[\s:|-]+\|\s*$', l):
                continue
            if l.lstrip().startswith('|'):
                cells = [c.strip() for c in l.strip().strip('|').split('|')]
                res.append('· ' + cells[0] + ' : ' + ' / '.join(cells[1:]))
                continue
            l = re.sub(r'^#{2,3}\s+', '■ ', l)
            l = re.sub(r'^\s*[-*]\s+', '· ', l)
            l = l.replace('**', '')
            res.append(l)
        # 표 첫 줄(머리글)은 뺀다
        if ls[0].lstrip().startswith('|') and len(res) > 1:
            res = res[1:]
        out.append('\n'.join(res))
    return '\n\n'.join(out)


# 2026-12-16 사용자: "엔터 넘어가는 곳 가독성 좋게" — 긴 문단은 한 문장씩 줄 바꾸고 2문장마다 한 줄 띄운다(휴대폰에서 덜 빽빽하게)
SENT_END = re.compile(r'(?<=[.!?])\s+(?=[^\s.!?])|(?<=:\))\s+|(?<=😊)\s+|(?<=\^\^)\s+')


def airy(text):
    out = []
    for para in text.split('\n\n'):
        one_line = '\n' not in para
        prose = not re.match(r'^(■|·|👉|\d+[.)]|\[카드|https?://)', para.strip())
        if one_line and prose and len(para) > 60:
            sents = [x.strip() for x in SENT_END.split(para.strip()) if x.strip()]
            out.extend('\n'.join(sents[i:i + 2]) for i in range(0, len(sents), 2))
        else:
            out.append(para)
    return '\n\n'.join(out)


page = airy(to_plain(body))

# 카드 사진 (2026-12-08 사용자: "사진이 없는데?") — 네이버와 같은 카드 장치로 티스토리 글 내용에 맞춰 새로 만든다(글이 달라서 그림도 다름)
cards = []
try:
    os.environ['CLIP'] = '0'
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blog_cards
    page, cards = blog_cards.make(title, page, 'out/tistory_cards', category)
except Exception as e:
    print('카드 실패(글만 보냄):', e)


def tg(text):
    data = urllib.parse.urlencode({'chat_id': CHAT, 'text': text, 'disable_web_page_preview': 'true'}).encode()
    with urllib.request.urlopen(f'https://api.telegram.org/bot{TG}/sendMessage', data, timeout=60) as r:
        return json.loads(r.read())


tg(f'🟧━━━━━━━━━━━━━\n▶▶ 여기부터 【{BLOG_ID}】에 올릴 글\n🟧━━━━━━━━━━━━━')
tg(f'🟧 [티스토리 · 공부 길잡이] 📝 {title}\n✅ 올릴 곳: mystory79222.tistory.com\n📂 카테고리: 【 {category} 】\n'
   + ('\n'.join(warn) + '\n' if warn else '')
   + '① 아래 카드 사진 저장 → ② 글쓰기, 제목·본문 붙여넣기(여러 개면 순서대로) → ③ [카드 N] 자리에 N번째 사진 넣기 → ④ 📌 대표 이미지를 맨 아래 넣고 클릭 → [대표] → ⑤ ■ 로 시작하는 줄은 [제목2]로 바꾸면 더 좋아요(안 해도 됨) → ⑥ 카테고리·태그 넣고 [공개] 발행')
tg(title)
chunk = ''
for part in page.split('\n'):
    if len(chunk) + len(part) + 1 > 3800:
        tg(chunk.strip()); chunk = ''
    chunk += part + '\n'
if chunk.strip():
    tg(chunk.strip())
if cards:
    CRLF = '\r\n'
    b = '----tcards'
    media, parts = [], []
    for k, pth in enumerate(cards, 1):
        media.append({'type': 'photo', 'media': f'attach://c{k}', **({'caption': f'【{BLOG_ID}】 카드 1~{len(cards)} (순서대로)'} if k == 1 else {})})
        parts.append((f'--{b}{CRLF}Content-Disposition: form-data; name="c{k}"; filename="{k}.jpg"{CRLF}Content-Type: image/jpeg{CRLF}{CRLF}').encode()
                     + open(pth, 'rb').read() + CRLF.encode())
    head = (f'--{b}{CRLF}Content-Disposition: form-data; name="chat_id"{CRLF}{CRLF}{CHAT}{CRLF}'
            f'--{b}{CRLF}Content-Disposition: form-data; name="media"{CRLF}{CRLF}{json.dumps(media, ensure_ascii=False)}{CRLF}').encode()
    req = urllib.request.Request(f'https://api.telegram.org/bot{TG}/sendMediaGroup', head + b''.join(parts) + f'--{b}--{CRLF}'.encode(),
                                 {'Content-Type': f'multipart/form-data; boundary={b}'})
    urllib.request.urlopen(req, timeout=120).read()
    print('카드', len(cards), '장 보냄')
# 대표 이미지(글씨 없는 1600x900) — 2026-12-08 사용자: 글 맨 위 배경에 카드 큰 글씨가 흐리게 비쳐 보임
# 12-16 사용자: 대표 이미지를 글마다 규격에 맞게 — 위 블로그명·아래 제목, 가운데(글 맨 위 배경 자리)는 무늬만
if True:
    import tistory_cover
    cov = tistory_cover.make(category, title, 'out/tistory_cards/cover.jpg')
    CRLF = '\r\n'; b = '----tcover'
    cap = '📌 대표 이미지 — 본문 맨 아래에 넣고, 이 사진 클릭 → [대표] 눌러 주세요'
    data = (f'--{b}{CRLF}Content-Disposition: form-data; name="chat_id"{CRLF}{CRLF}{CHAT}{CRLF}'
            f'--{b}{CRLF}Content-Disposition: form-data; name="caption"{CRLF}{CRLF}{cap}{CRLF}'
            f'--{b}{CRLF}Content-Disposition: form-data; name="photo"; filename="cover.jpg"{CRLF}Content-Type: image/jpeg{CRLF}{CRLF}').encode()         + open(cov, 'rb').read() + f'{CRLF}--{b}--{CRLF}'.encode()
    urllib.request.urlopen(urllib.request.Request(f'https://api.telegram.org/bot{TG}/sendPhoto', data, {'Content-Type': f'multipart/form-data; boundary={b}'}), timeout=60).read()
    print('대표 이미지 보냄')
tg('🏷 태그(복사해서 태그 칸에)\n' + ', '.join(t.replace(' ', '') for t in tags))
tg(f'🟧━━━━━━━━━━━━━\n■■ 【{BLOG_ID}】 글 끝\n🟧━━━━━━━━━━━━━')
print('티스토리 보냄:', title, '|', category, '|', warn)
