"""블로그 글 줄 나눔 (2026-12-16 사용자: "엔터 넘어가는 곳 가독성 좋게", "네이버 글도")
긴 설명 줄은 한 문장씩 줄을 바꾸고 2문장마다 빈 줄을 넣는다. 휴대폰에서 덜 빽빽하게.
목록(·)·소제목(■)·링크(👉)·카드 자리·괄호 해석·짧은 줄은 그대로 둔다.
blog-send.py(네이버 3개 블로그)와 tistory-send.py 가 같이 쓴다."""
import re

SENT_END = re.compile(r'(?<=[.!?])\s+(?=[^\s.!?])|(?<=:\))\s+|(?<=😊)\s+|(?<=\^\^)\s+')
KEEP = re.compile(r'^\s*(■|·|-|👉|📞|💬|\d+[.)]|\[카드|https?://|태그:|\()')


def _split_line(line):
    if len(line) <= 60 or KEEP.match(line):
        return [line]
    # 따옴표 안("…인가요? …되나요?")은 한 덩어리로 — 잠깐 다른 글자로 바꿔 두고 나눈 뒤 되돌린다
    quotes = []
    def hold(m):
        quotes.append(m.group(0))
        return f'\x00{len(quotes) - 1}\x00'
    held = re.sub(r'"[^"]*"|“[^”]*”|\'[^\']*\'', hold, line.strip())
    back = lambda t: re.sub(r'\x00(\d+)\x00', lambda m: quotes[int(m.group(1))], t)
    s = [back(x.strip()) for x in SENT_END.split(held) if x.strip()]
    return ['\n'.join(s[i:i + 2]) for i in range(0, len(s), 2)]


def airy(text):
    out = []
    for para in text.split('\n\n'):
        cur = []
        for line in para.split('\n'):
            parts = _split_line(line)
            if len(parts) == 1:
                cur.append(parts[0])
                continue
            if cur:                      # 나눈 긴 줄 앞뒤는 빈 줄로 띄운다
                out.append('\n'.join(cur))
                cur = []
            out.extend(parts)
        if cur:
            out.append('\n'.join(cur))
    return '\n\n'.join(out)
