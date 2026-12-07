"""네이버 자동완성으로 '실제로 사람들이 검색하는 말'을 모아 sns/keywords_real.txt 로 저장 (2026-12-07)
사용자 요청: "블로그 키워드 실제 유입되는 검색하는 키워드로, 아무거나 넣지 말고".
- 네이버 검색창 자동완성(ac.search.naver.com)은 많이 검색된 말만 보여 준다 → 지어낸 키워드를 막는다.
- 씨앗 말마다 자동완성 10개, 그 결과 중 앞쪽 몇 개는 한 번 더 넓힌다.
- 블로그 루틴은 이 파일에서 핵심 키워드를 골라 제목 앞쪽에 그대로 쓴다(sns/REGION_RULES.md).
실행: python sns/naver_kw.py   (GitHub Actions keywords.yml 가 매주 다시 만든다)"""
import json, os, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def ac(q):
    u = 'https://ac.search.naver.com/nx/ac?' + urllib.parse.urlencode({'q': q, 'con': 0, 'frm': 'nv', 'ans': 2, 'r_format': 'json', 'r_enc': 'UTF-8', 'r_unicode': 0, 't_koreng': 1, 'run': 2, 'rev': 4, 'q_enc': 'UTF-8', 'st': 100})
    try:
        with urllib.request.urlopen(u, timeout=15) as r:
            d = json.loads(r.read().decode('utf-8'))
        return [x[0] for x in (d.get('items') or [[]])[0]]
    except Exception as e:
        print('  실패', q, e)
        return []

# 국내 국제학교 이름(학교 데이터에서) — 학교 이름 + 과외/학비/입학 검색이 실제로 많다
def schools():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '데이터', 'intl-schools-data.js')
    t = open(p, encoding='utf-8').read()
    out = []
    for m in re.finditer(r'\{n:"([^"]+)"[^}]*t:"국내"', t):
        n = re.sub(r'\s*(서울캠퍼스|판교캠퍼스)$', '', m.group(1))
        out.append(n.replace(' ', '') if len(n) > 8 else n)
    return list(dict.fromkeys(out))

GROUPS = {
  '국제학교·유학 (공부 길잡이 13시 · 사이트 글)': ['국제학교 과외', '국제학교 영어', '국제학교 수학', '국제학교 학비', '국제학교 입학', '국제학교 편입', 'IB 과외', 'IB 수학', 'IB 영어', 'AP 과외', 'AP 미적분', 'IGCSE', 'SAT 과외', '토플 과외', '아이엘츠', '영어 에세이', '겨울방학 영어캠프', '겨울캠프', '조기유학', '보딩스쿨', '주재원 자녀', '해외 국제학교', '싱가포르 국제학교', '말레이시아 국제학교', '베트남 국제학교', '중국 국제학교'],
  '중고등 (공부 길잡이 15:10 · 티쳐포유)': ['예비고1', '예비중1', '예비고2', '예비고3', '예비중3', '예비중2', '중1 수학', '중2 수학', '중3 수학', '고1 수학', '공통수학', '통합과학', '통합사회', '고1 국어', '중학교 영어 문법', '수능 국어', '수능 수학', '수능 영어', '내신 5등급제', '고교학점제', '겨울방학 공부', '겨울방학 선행', '과외', '화상과외', '수행평가'],
  '자판기마켓': ['자판기', '자판기 창업', '무인 자판기', '음료 자판기', '스낵 자판기', '자판기 렌탈', '자판기 가격', '무인매장', '무인창업', '키오스크 자판기', '커피 자판기', '아이스크림 자판기'],
  '말트임 (성인 회화)': ['전화영어', '화상영어', '성인 영어회화', '직장인 영어', '영어회화 독학', '비즈니스 영어', '토익스피킹', '오픽', '영어 면접', '중국어회화', '중국어 독학', 'HSK', '일본어회화', '일본어 독학', 'JLPT', '스페인어 회화', '여행 영어', '주재원 영어'],
}

# 글 키워드로 쓸 수 없는 검색어(취업·길찾기·연예인·시설 등)는 뺀다
BAD = re.compile(r'채용|구인|알바|연봉|주소|가는\s*법|가는길|주차|맛집|카페|날씨|아이스링크|수영장|교복|보스만|징후|드라마|영화|노래|가사|뜻|나무위키|위키|사고|사건|뉴스|사건|비리|폐교|후기\s*디시|디시|블라인드|교사\s*채용|teacher|job')

def main():
    lines = ['# 네이버 자동완성 = 실제로 많이 검색되는 말 (자동 생성, 고치지 말 것 — sns/naver_kw.py)', f'# 만든 날: {time.strftime("%Y-%m-%d")}', '# 쓰는 법: 블로그·사이트 글 제목의 핵심 키워드는 이 목록에 있는 말을 띄어쓰기까지 그대로 쓴다. 지역은 REGION_RULES 대로 앞에 붙인다.', '']
    groups = dict(GROUPS)
    groups['국내 국제학교 이름 (학교 글·학교 페이지)'] = schools()
    for g, seeds in groups.items():
        got = []
        for s in seeds:
            r = ac(s); got += r
            for x in r[:3]:   # 앞쪽 3개는 한 번 더 넓힌다
                if x != s: got += ac(x)
            time.sleep(0.25)
        seen = list(dict.fromkeys(k for k in got if k and len(k) <= 25))
        # 연예인·드라마 같은 엉뚱한 자동완성 걸러내기 — 씨앗 낱말을 하나라도 포함한 것만
        stems = set(w for s in seeds for w in s.split() if len(w) >= 2)
        keep = [k for k in seen if any(w in k for w in stems) and not BAD.search(k)]
        lines += [f'[{g}] ({len(keep)}개)'] + keep + ['']
        print(g, len(keep))
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'keywords_real.txt')
    open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('저장:', p)

if __name__ == '__main__':
    main()
