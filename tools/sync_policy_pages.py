#!/usr/bin/env python3
"""privacy.html 을 원본으로 terms.html·location.html 을 다시 만든다.
세 페이지 내용이 같으므로 대표 주소(canonical)는 셋 다 privacy.html 로 둔다.
(각자 자기 주소를 대표로 두면 Search Console 에 '중복 페이지, Google에서 사용자와 다른 표준을 선택함'이 뜬다 — 2026-12-17)
사이트맵에는 privacy.html 만 넣고, 사본에는 hreflang 을 넣지 않는다.
세 페이지는 같은 문서(개인정보처리방침·이용약관·위치기반서비스 약관)를 담고
제목·대표 주소·처음 여는 탭만 다르다. 한 곳만 고치면 나머지가 낡으므로
정책 문구를 고친 뒤에는 반드시 이 스크립트를 돌린다:  python3 tools/sync_policy_pages.py
--check 를 붙이면 고치지 않고 서로 다른지만 검사한다(다르면 종료코드 1)."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'privacy.html').read_text(encoding='utf-8')
pages = {
    'terms.html':    ('이용약관 · 연링크', 'terms'),
    'location.html': ('위치기반서비스 이용약관 · 연링크', 'location'),
}
def make(title, view):
    s = src
    for old, new in [('<title>개인정보처리방침 · 연링크</title>', f'<title>{title}</title>'),
                     ('<link rel="alternate" hreflang="ko" href="https://yeonlink.com/privacy.html">\n'
                      '<link rel="alternate" hreflang="en" href="https://yeonlink.com/en.html">\n'
                      '<link rel="alternate" hreflang="x-default" href="https://yeonlink.com/en.html">\n', ''),
                     ("if(views.indexOf(h)<0)h='privacy';", f"if(views.indexOf(h)<0)h='{view}';")]:
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    # 페이지마다 큰 제목(h1)은 하나만: 처음 여는 탭의 제목만 h1 로 둔다
    s = re.sub(r'<h1 id="t-privacy">(.*?)</h1>', r'<h2 class="h1" id="t-privacy">\1</h2>', s)
    s, n = re.subn(rf'<h2 class="h1" id="t-{view}">(.*?)</h2>', r'<h1 id="t-' + view + r'">\1</h1>', s)
    assert n == 1, view
    return s
bad = 0
for name, (title, view) in pages.items():
    want = make(title, view); p = root / name
    if p.read_text(encoding='utf-8') != want:
        bad += 1
        if '--check' in sys.argv: print('다름:', name)
        else: p.write_text(want, encoding='utf-8'); print('맞춤:', name)
sys.exit(1 if bad and '--check' in sys.argv else 0)
