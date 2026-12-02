"""카톡 프사 홍보 이미지 — 매주 월·목 (2026-12-02 사용자: "일주일에 두 번 카톡 프사로 홍보, 시기에 맞게, 맨날 똑같은 거 말고")
- 중·고등 1:1 과외 홍보 포스터 1080x1080. 사이트 이름·주소는 넣지 않는다(사용자 요청) — 전화번호만.
- 주제: 지금 달에 맞는 것만 고른다(겨울방학·예비 학년·새 학기·중간/기말·여름방학·수능 등).
- 모양: 배치 3종 × 색 7종 × 그림 3종을 날짜로 돌려서 같은 조합이 연달아 나오지 않게 한다.
- 지어낸 숫자(성적 향상 %, 합격률 등)·가짜 후기는 넣지 않는다.
- HTML 을 만들어 크롬(headless)으로 찍는다. 그림 이모지는 서버에 글꼴이 없어 쓰지 않고 SVG 아이콘을 쓴다.
실행: python sns/kakao_poster.py [날짜 YYYY-MM-DD] → out/kakao/poster.png, 텔레그램(TG_TOKEN 있으면)으로 보냄."""
import datetime, json, os, shutil, subprocess, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join('out', 'kakao')
TEL = '010-5577-3067'

# ---------- 주제 (m = 쓰는 달) ----------
T = [
    dict(m=[12, 1, 2], top='방학 2달, 다음 학년 첫 시험까지!', h1='겨울방학', h2='단기특강', sub='예비중1 · 예비중2 · 예비중3 · 예비고1 · 예비고2 · 예비고3',
         chips=['국어', '영어', '수학', '사회', '과학'], checks=['학년·과목별 방학 2달 계획', '지난 학년 구멍부터 다시 잡기', '새 학기 진도 미리 보기', '방문 · 화상 수업 선택'], snow=True),
    dict(m=[12, 1, 2], top='고등 첫 내신이 대입의 출발점!', h1='예비고1', h2='고등 첫 내신 대비', sub='2022 개정 공통과목 미리 준비',
         chips=['공통국어', '공통수학', '공통영어', '통합사회', '통합과학'], checks=['중3 이차방정식·함수 점검', '고1 1학기 진도 미리 보기', '서술형 · 수행평가 대비', '우리 학교 시험 범위 맞춤'], snow=True),
    dict(m=[12, 1, 2], top='초등 → 중등, 공부 방식이 바뀌는 때!', h1='예비중1', h2='중학교 첫 준비', sub='겨울방학에 기초와 공부 습관 완성',
         chips=['중1 수학', '영어 문법', '국어 읽기', '서술형', '공부 습관'], checks=['초등 연산 구멍 확인', '정수와 유리수 · 일차방정식', '중1 영어 문법 기초', '서술형 · 수행평가 쓰는 법'], snow=True),
    dict(m=[12, 1, 2], top='마지막 내신과 수능을 함께!', h1='예비고3', h2='수능 기초 다지기', sub='겨울방학에 수능 개념 1회독',
         chips=['국어', '수학', '영어', '탐구', '내신'], checks=['수능 기출 유형 분석', '약한 영역 집중 보충', '고3 1학기 내신 미리 보기', '목표(수시·정시)별 계획'], snow=True),
    dict(m=[12, 1], top='기말고사 끝! 이제 진짜 준비할 때', h1='새 학년', h2='미리 준비반', sub='지난 학년 정리 + 다음 학기 선행',
         chips=['국어', '영어', '수학', '사회', '과학'], checks=['지난 시험 오답 분석', '약한 단원 다시 잡기', '다음 학기 교과서 미리 보기', '1:1 맞춤 계획표'], snow=True),
    dict(m=[2, 3], top='새 학기, 첫 단추가 중요합니다', h1='새 학기', h2='1:1 맞춤과외', sub='중 · 고등 내신 · 수행평가 · 수능',
         chips=['국어', '영어', '수학', '사회', '과학'], checks=['새 교과서 진도에 맞춰', '첫 수행평가 준비', '공부 습관 · 계획 관리', '방문 · 화상 수업 선택'], snow=False),
    dict(m=[3, 4, 9, 10], top='시험 4주 전, 지금 시작하세요', h1='중간고사', h2='집중 대비', sub='우리 학교 시험 범위 맞춤 1:1',
         chips=['국어', '영어', '수학', '사회', '과학'], checks=['학교 시험 범위 분석', '교과서 · 부교재 정리', '서술형 답안 연습', '시험 직전 총정리'], snow=False),
    dict(m=[5, 6, 11, 12], top='한 번 더 오를 기회!', h1='기말고사', h2='집중 대비', sub='중간고사 오답부터 다시 잡기',
         chips=['국어', '영어', '수학', '사회', '과학'], checks=['중간고사 오답 분석', '학교별 출제 경향 맞춤', '수행평가 · 서술형 대비', '시험 직전 총정리'], snow=False),
    dict(m=[6, 7, 8], top='방학이 2학기 성적을 바꿉니다', h1='여름방학', h2='집중특강', sub='1학기 구멍 메우기 + 2학기 미리 보기',
         chips=['국어', '영어', '수학', '사회', '과학'], checks=['1학기 약한 단원 보충', '2학기 진도 미리 보기', '학년별 방학 계획', '방문 · 화상 수업 선택'], snow=False),
    dict(m=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], top='같은 과목도 학교마다 시험이 다릅니다', h1='국·영·수', h2='1:1 맞춤과외', sub='중 · 고등 내신 · 수행평가 · 수능',
         chips=['국어', '영어', '수학', '사회', '과학'], checks=['우리 학교 진도 · 시험 범위 맞춤', '약한 단원부터 1:1 집중', '시험 4주 전 대비 계획', '방문 · 화상 수업 선택'], snow=False),
    dict(m=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], top='말하기 수행평가부터 제2외국어까지', h1='외국어', h2='1:1 과외', sub='영어 말하기 · 중국어 · 일본어 · 학생 HSK · JLPT',
         chips=['영어 말하기', '중국어', '일본어', 'HSK', 'JLPT'], checks=['말하기 수행평가 대비', '제2외국어 내신 · 수능', '학생 HSK · JLPT 급수', '방문 · 화상 수업 선택'], snow=False),
    dict(m=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], top='개념부터 실전까지', h1='수학', h2='1:1 맞춤과외', sub='중등 수학 · 공통수학 · 대수 · 미적분 · 확통',
         chips=['개념', '유형', '서술형', '오답', '실전'], checks=['막힌 단원부터 다시', '학교 기출 유형 연습', '풀이 과정 쓰기 훈련', '오답 노트 관리'], snow=False),
    dict(m=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], top='문법부터 서술형까지', h1='영어', h2='1:1 맞춤과외', sub='중 · 고등 내신 영어 · 수능 영어',
         chips=['문법', '독해', '어휘', '서술형', '말하기'], checks=['교과서 · 부교재 본문 분석', '학교 서술형 영작 연습', '수능 유형별 독해', '말하기 수행평가 대비'], snow=False),
]

# 색 (배경 그라데이션, 강조 띠, 도장)
P = [
    ('linear-gradient(160deg,#0b3a63 0%,#0369a1 55%,#38bdf8 100%)', '#fde047', '#e11d48'),
    ('linear-gradient(160deg,#1e1b4b 0%,#4338ca 60%,#818cf8 100%)', '#fde047', '#e11d48'),
    ('linear-gradient(160deg,#064e3b 0%,#0f766e 55%,#2dd4bf 100%)', '#fde047', '#e11d48'),
    ('linear-gradient(160deg,#7c2d12 0%,#ea580c 55%,#fdba74 100%)', '#fef08a', '#1e3a8a'),
    ('linear-gradient(160deg,#831843 0%,#db2777 55%,#f9a8d4 100%)', '#fde047', '#1e3a8a'),
    ('linear-gradient(160deg,#0f172a 0%,#1e3a8a 55%,#3b82f6 100%)', '#facc15', '#ef4444'),
    ('linear-gradient(160deg,#3f2d1c 0%,#92400e 55%,#f59e0b 100%)', '#fef3c7', '#b91c1c'),
]

ICON = {   # 과목 칩 아이콘 (단순 SVG)
    'book': '<path d="M4 5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2zM4 19V5M8 7h6M8 11h6"/>',
    'abc': '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M7 15l2-6 2 6M7.7 13h2.6M14 9v6h2a1.5 1.5 0 0 0 0-3h-2 1.6a1.4 1.4 0 0 0 0-3H14"/>',
    'tri': '<path d="M4 20L20 4v16zM8 20v-4M12 20v-3M16 20v-4M14 14h3v3"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    'flask': '<path d="M9 3h6M10 3v6L4 19a1.5 1.5 0 0 0 1.3 2h13.4A1.5 1.5 0 0 0 20 19l-6-10V3M7 15h10"/>',
    'chat': '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
    'pen': '<path d="M4 20l4-1 11-11-3-3L5 16zM14 6l3 3"/>',
    'cal': '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    'star': '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
}
def icon_for(name):
    for k, v in [('국어', 'book'), ('읽기', 'book'), ('영어', 'abc'), ('문법', 'abc'), ('수학', 'tri'), ('사회', 'globe'), ('탐구', 'globe'),
                 ('과학', 'flask'), ('중국어', 'chat'), ('일본어', 'chat'), ('말하기', 'chat'), ('HSK', 'star'), ('JLPT', 'star'), ('서술형', 'pen'),
                 ('습관', 'cal'), ('내신', 'cal'), ('오답', 'pen'), ('실전', 'star'), ('개념', 'book'), ('유형', 'tri'), ('독해', 'book'), ('어휘', 'abc')]:
        if k in name:
            return v
    return 'star'
def svg_icon(name, color):
    return f'<svg viewBox="0 0 24 24" width="46" height="46" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICON[icon_for(name)]}</svg>'

# 그림 3종: 사이트 첫 화면 그림(여학생) / 책상 정물(책·연필·달력) / 목표(과녁·트로피)
ART_DESK = '''<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg"><rect width="400" height="400" fill="#eaf4fc"/>
<rect x="0" y="300" width="400" height="100" fill="#d6e4f0"/>
<g><rect x="40" y="250" width="190" height="34" rx="5" fill="#1e3a5f"/><rect x="52" y="216" width="170" height="34" rx="5" fill="#0284c7"/><rect x="34" y="182" width="180" height="34" rx="5" fill="#f59e0b"/><rect x="48" y="148" width="160" height="34" rx="5" fill="#e11d48"/><rect x="40" y="114" width="176" height="34" rx="5" fill="#7c3aed"/>
<g font-family="Pretendard,sans-serif" font-weight="800" font-size="18" fill="#fff"><text x="60" y="273">수학</text><text x="70" y="239">영어</text><text x="52" y="205">국어</text><text x="66" y="171">과학</text><text x="58" y="137">사회</text></g></g>
<g transform="rotate(-8 300 240)"><rect x="250" y="150" width="110" height="130" rx="10" fill="#fff" stroke="#cbd5e1" stroke-width="3"/><rect x="250" y="150" width="110" height="32" rx="10" fill="#ef4444"/><g fill="#cbd5e1"><rect x="266" y="198" width="14" height="14" rx="3"/><rect x="290" y="198" width="14" height="14" rx="3"/><rect x="314" y="198" width="14" height="14" rx="3"/><rect x="266" y="222" width="14" height="14" rx="3"/><rect x="290" y="222" width="14" height="14" rx="3" fill="#0284c7"/><rect x="314" y="222" width="14" height="14" rx="3"/><rect x="266" y="246" width="14" height="14" rx="3"/></g></g>
<g transform="rotate(-30 300 330)"><rect x="220" y="322" width="160" height="14" rx="6" fill="#facc15"/><path d="M380 322l22 7-22 7z" fill="#fcd9b6"/><rect x="210" y="322" width="16" height="14" rx="3" fill="#f472b6"/></g>
<circle cx="330" cy="70" r="34" fill="#fde047" opacity=".7"/></svg>'''
ART_GOAL = '''<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg"><rect width="400" height="400" fill="#fff7ed"/>
<g><circle cx="200" cy="190" r="130" fill="#fee2e2"/><circle cx="200" cy="190" r="98" fill="#fff"/><circle cx="200" cy="190" r="66" fill="#fecaca"/><circle cx="200" cy="190" r="34" fill="#fff"/><circle cx="200" cy="190" r="14" fill="#e11d48"/></g>
<g transform="rotate(-35 200 190)"><rect x="200" y="186" width="170" height="8" rx="4" fill="#1e3a5f"/><path d="M360 176l28 14-28 14z" fill="#0284c7"/></g>
<g font-family="Pretendard,sans-serif" font-weight="900" font-size="30" fill="#1e3a5f" text-anchor="middle"><text x="200" y="370">목표까지 한 걸음씩</text></g>
<g fill="#facc15"><path d="M60 70l6 12 13 2-9 9 2 13-12-6-12 6 2-13-9-9 13-2z"/><path d="M340 90l4 8 9 1-6 6 1 9-8-4-8 4 1-9-6-6 9-1z"/></g></svg>'''


def pick(day):
    kst_month = day.month
    pool = [t for t in T if kst_month in t['m']]
    seasonal = [t for t in pool if len(t['m']) < 12]
    # 시기 주제를 더 자주: 시기 주제 2번에 일반 주제 1번
    n = (day.toordinal() // 7) * 2 + (0 if day.weekday() < 3 else 1)   # 월=0, 목=1
    if seasonal and n % 3 != 2:
        topic = seasonal[(n - n // 3) % len(seasonal)]
    else:
        general = [t for t in pool if len(t['m']) == 12]
        topic = general[(n // 3) % len(general)]
    return topic, n % 3, P[n % len(P)], (n // 3) % 3   # 주제, 배치, 색, 그림


def html(topic, layout, pal, art, art_src):
    bg, hl, stamp = pal
    chips = ''.join(f'<div>{svg_icon(c, "#0f172a")}<span>{c}</span></div>' for c in topic['chips'])
    checks = ''.join(f'<div>{c}</div>' for c in topic['checks'])
    badge = '첫 테스트 수업<br><b>30분 무료</b>'
    art_html = {0: f'<img src="{art_src}" class="a0">', 1: f'<div class="a1">{ART_DESK}</div>', 2: f'<div class="a1">{ART_GOAL}</div>'}[art]
    snow = '<div class="snow"></div>' if topic.get('snow') else ''
    base = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css" rel="stylesheet">
<style>
html,body{{margin:0;width:1080px;height:1080px;overflow:hidden;font-family:Pretendard,'Noto Sans CJK KR','Malgun Gothic',sans-serif}}
.p{{position:relative;width:1080px;height:1080px;overflow:hidden;color:#fff;background:{bg}}}
.snow{{position:absolute;inset:0;background-image:radial-gradient(#fff 2.4px,transparent 2.8px),radial-gradient(rgba(255,255,255,.7) 1.6px,transparent 2px);background-size:70px 70px,43px 43px;background-position:0 0,20px 30px;opacity:.35}}
.tag{{background:#fff;color:#0f172a;border-radius:12px;padding:6px 14px;font-size:26px;font-weight:900;display:inline-block}}
.top{{font-size:36px;font-weight:800;font-style:italic;color:{hl}}}
.h1{{font-size:150px;font-weight:900;letter-spacing:-6px;line-height:1;text-shadow:0 8px 0 rgba(0,0,0,.18)}}
.h2{{display:inline-block;font-size:92px;font-weight:900;letter-spacing:-4px;line-height:1.05;color:#0f172a;background:{hl};padding:6px 26px 14px;border-radius:18px;box-shadow:0 10px 0 rgba(0,0,0,.18);transform:rotate(-1.5deg)}}
.sub{{font-size:26px;font-weight:700;color:rgba(255,255,255,.95);white-space:nowrap}}
.chips{{display:flex;gap:12px}}
.chips div{{background:#fff;color:#0f172a;border-radius:20px;width:110px;height:110px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;font-weight:900;font-size:20px;box-shadow:0 10px 24px rgba(0,0,0,.2);text-align:center;line-height:1.1}}
.card{{background:#fffdf5;color:#1e293b;border-radius:22px;padding:22px 28px;box-shadow:0 14px 30px rgba(0,0,0,.25);transform:rotate(-1deg)}}
.card div{{font-size:28px;font-weight:800;margin:6px 0;display:flex;gap:12px;align-items:center}}
.card div:before{{content:"✓";color:#fff;background:{stamp};border-radius:8px;width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;font-size:24px;font-weight:900;flex:none}}
.badge{{position:absolute;width:210px;height:210px;border-radius:50%;background:{stamp};color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-size:27px;font-weight:800;line-height:1.25;box-shadow:0 12px 30px rgba(0,0,0,.3);transform:rotate(10deg);border:6px solid #fff}}
.badge b{{font-size:1.6em;font-weight:900;color:{hl};white-space:nowrap}}
.photo{{position:absolute;border-radius:30px;overflow:hidden;border:8px solid #fff;box-shadow:0 18px 40px rgba(0,0,0,.3);background:#eaf4fc}}
.photo .a0{{position:absolute;width:660px;left:-215px;top:-50px}}
.photo .a1 svg{{width:100%;height:100%;display:block}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:110px;background:#0f172a;display:flex;align-items:center;justify-content:center;gap:24px}}
.bar .t{{background:{hl};color:#0f172a;font-weight:900;font-size:30px;padding:10px 22px;border-radius:999px}}
.bar .n{{font-size:64px;font-weight:900;letter-spacing:-1px;color:#fff}}
.abs{{position:absolute}}
</style></head><body><div class="p">{snow}'''
    if layout == 0:   # 왼쪽 글 + 오른쪽 아래 액자 그림
        body = f'''<div class="abs" style="left:60px;top:52px"><span class="tag">중·고등 1:1 과외</span></div>
<div class="abs top" style="left:60px;top:118px;transform:rotate(-2deg)">{topic['top']}</div>
<div class="abs h1" style="left:56px;top:178px">{topic['h1']}</div>
<div class="abs" style="left:56px;top:338px"><span class="h2">{topic['h2']}</span></div>
<div class="abs sub" style="left:62px;top:484px">{topic['sub']}</div>
<div class="abs chips" style="left:60px;top:540px">{chips}</div>
<div class="abs card" style="left:60px;top:684px;width:500px">{checks}</div>
<div class="photo" style="right:52px;bottom:150px;width:400px;height:430px;transform:rotate(2deg)">{art_html}</div>
<div class="badge" style="right:60px;top:110px;font-size:26px">{badge}</div>'''
    elif layout == 1:   # 가운데 정렬 제목 + 아래 그림·체크 나란히
        body = f'''<div class="abs" style="left:0;right:0;top:48px;text-align:center"><span class="tag">중·고등 1:1 과외</span></div>
<div class="abs top" style="left:0;right:0;top:110px;text-align:center">{topic['top']}</div>
<div class="abs h1" style="left:0;right:0;top:164px;text-align:center">{topic['h1']}</div>
<div class="abs" style="left:0;right:0;top:324px;text-align:center"><span class="h2">{topic['h2']}</span></div>
<div class="abs sub" style="left:0;right:0;top:470px;text-align:center">{topic['sub']}</div>
<div class="abs chips" style="left:0;right:0;top:524px;justify-content:center">{chips}</div>
<div class="photo" style="left:60px;bottom:150px;width:380px;height:280px;transform:rotate(-2deg)">{art_html}</div>
<div class="abs card" style="right:60px;bottom:160px;width:500px">{checks}</div>
<div class="badge" style="right:36px;top:40px;width:190px;height:190px;font-size:22px">{badge}</div>'''
    else:   # 위 색 띠 제목 + 아래 흰 바탕 (밝은 버전)
        body = f'''<div class="abs" style="left:0;top:0;right:0;height:520px;background:{bg}"></div>
<div class="abs" style="left:0;top:520px;right:0;bottom:110px;background:#f8fafc"></div>
<div class="abs" style="left:60px;top:52px"><span class="tag">중·고등 1:1 과외</span></div>
<div class="abs top" style="left:60px;top:118px">{topic['top']}</div>
<div class="abs h1" style="left:56px;top:176px">{topic['h1']}</div>
<div class="abs" style="left:56px;top:336px"><span class="h2">{topic['h2']}</span></div>
<div class="abs sub" style="left:62px;top:466px">{topic['sub']}</div>
<div class="photo" style="right:56px;top:96px;width:330px;height:330px;transform:rotate(3deg)">{art_html}</div>
<div class="abs chips" style="left:60px;top:560px">{chips}</div>
<div class="abs card" style="left:60px;top:716px;width:900px;transform:none;display:grid;grid-template-columns:1fr 1fr;column-gap:20px">{checks}</div>
<div class="abs" style="left:60px;right:60px;top:880px;text-align:center;font-size:34px;font-weight:900;color:#0f172a">지금 상담하고 <span style="color:{stamp}">무료 테스트 수업</span> 받아 보세요!</div>
<div class="badge" style="right:60px;top:540px;width:190px;height:190px;font-size:22px">{badge}</div>'''
    return base + body + f'<div class="bar"><span class="t">상담문의</span><span class="n">{TEL}</span></div></div></body></html>'


def render(src, png):
    chrome = next((c for c in ['google-chrome', 'chromium', 'chromium-browser', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'] if shutil.which(c) or os.path.exists(c)), None)
    if not chrome:
        sys.exit('크롬 없음')
    subprocess.run([chrome, '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars', '--virtual-time-budget=8000',
                    '--window-size=1080,1080', f'--screenshot={os.path.abspath(png)}', 'file://' + os.path.abspath(src).replace('\\', '/')],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    day = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).date()
    topic, layout, pal, art = pick(day)
    os.makedirs(OUT, exist_ok=True)
    art_src = 'hero-art.svg'
    try:
        urllib.request.urlretrieve('https://teacher4u.co.kr/hero-art.svg', os.path.join(OUT, art_src))
    except Exception:
        art = 1
    src, png = os.path.join(OUT, 'poster.html'), os.path.join(OUT, f'kakao_{day}.png')
    open(src, 'w', encoding='utf-8').write(html(topic, layout, pal, art, art_src))
    render(src, png)
    print('카톡 프사 이미지:', png, topic['h1'], topic['h2'], '배치', layout, '그림', art)
    tok = os.environ.get('TG_TOKEN')
    if tok:
        chat = os.environ.get('TG_CHAT') or '-5447586522'
        cap = f"📱 [카톡 프사 홍보] {topic['h1']} {topic['h2']}\n이미지를 길게 눌러 저장 → 카톡 프로필 사진으로 바꿔 주세요."
        b = '----kakao'
        body = (f'--{b}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{chat}\r\n'
                f'--{b}\r\nContent-Disposition: form-data; name="caption"\r\n\r\n{cap}\r\n'
                f'--{b}\r\nContent-Disposition: form-data; name="document"; filename="{os.path.basename(png)}"\r\nContent-Type: image/png\r\n\r\n').encode() + open(png, 'rb').read() + f'\r\n--{b}--\r\n'.encode()
        req = urllib.request.Request(f'https://api.telegram.org/bot{tok}/sendDocument', body, {'Content-Type': f'multipart/form-data; boundary={b}'})
        urllib.request.urlopen(req, timeout=60).read()
        print('텔레그램 보냄')


if __name__ == '__main__':
    main()
