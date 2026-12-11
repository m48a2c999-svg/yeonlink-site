#!/usr/bin/env python3
"""privacy.html 을 원본으로 terms.html·location.html 을 다시 만든다.
세 페이지는 같은 문서(개인정보처리방침·이용약관·위치기반서비스 약관)를 담고
제목·대표 주소·처음 여는 탭만 다르다. 한 곳만 고치면 나머지가 낡으므로
정책 문구를 고친 뒤에는 반드시 이 스크립트를 돌린다:  python3 tools/sync_policy_pages.py
--check 를 붙이면 고치지 않고 서로 다른지만 검사한다(다르면 종료코드 1)."""
import sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'privacy.html').read_text(encoding='utf-8')
pages = {
    'terms.html':    ('이용약관 · 연링크', 'terms'),
    'location.html': ('위치기반서비스 이용약관 · 연링크', 'location'),
}
def make(title, view):
    s = src
    for old, new in [('<title>개인정보처리방침 · 연링크</title>', f'<title>{title}</title>'),
                     ('<link rel="canonical" href="https://yeonlink.com/privacy.html">',
                      f'<link rel="canonical" href="https://yeonlink.com/{view}.html">'),
                     ("if(views.indexOf(h)<0)h='privacy';", f"if(views.indexOf(h)<0)h='{view}';")]:
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    return s
bad = 0
for name, (title, view) in pages.items():
    want = make(title, view); p = root / name
    if p.read_text(encoding='utf-8') != want:
        bad += 1
        if '--check' in sys.argv: print('다름:', name)
        else: p.write_text(want, encoding='utf-8'); print('맞춤:', name)
sys.exit(1 if bad and '--check' in sys.argv else 0)
