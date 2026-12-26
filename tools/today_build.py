# -*- coding: utf-8 -*-
"""today/q.js 만들기 — 웹 '오늘의 질문' 페이지가 쓰는 질문 목록.
앱 저장소의 질문 원본(시드 + 0023 영문 + 0035 추가분)을 읽어 서버와 같은 순환 규칙으로 계산할 수 있게 내보낸다.
사용: python3 tools/today_build.py /path/to/yeonlink-app
질문 은행을 바꾸면(추가·비활성) 이 스크립트를 다시 돌리고 today/q.js 를 같이 올린다.
서버 규칙(0023 _question_for): daily_questions 에 그 날짜가 있으면 그 질문, 없으면 active 질문을 id 순으로 놓고 (날짜-2026-01-01) % 개수 번째.
"""
import io, re, sys, json, os
app = sys.argv[1]
mig = os.path.join(app, 'server/supabase/migrations')
def rd(p): return io.open(p, encoding='utf-8').read()
def unq(s): return s.replace("''", "'")
Q = {}
# 1~30: 시드(한국어) + 0023(영문)
for m in re.finditer(r"\(\s*(\d+)\s*,\s*'((?:[^']|'')*)'\s*\)", rd(os.path.join(app, 'server/supabase/seed/questions.sql'))):
    Q[int(m.group(1))] = [unq(m.group(2)), '', True]
en = {unq(a): unq(b) for a, b in re.findall(r"\('((?:[^']|'')*)',\s*'((?:[^']|'')*)'\)", rd(os.path.join(mig, '0023_global.sql')))}
for i, v in Q.items():
    v[1] = en.get(v[0], '')
# 31~96: 0035
for m in re.finditer(r"\(\s*(\d+)\s*,\s*'((?:[^']|'')*)'\s*,\s*'((?:[^']|'')*)'\s*,\s*(true|false)\s*\)", rd(os.path.join(mig, '0035_questions_90_season.sql'))):
    Q[int(m.group(1))] = [unq(m.group(2)), unq(m.group(3)), m.group(4) == 'true']
ids = sorted(Q)
assert ids == list(range(1, 97)), ids
assert all(Q[i][0] and Q[i][1] for i in ids), [i for i in ids if not (Q[i][0] and Q[i][1])]
active = [i for i in ids if Q[i][2]]
assert active == list(range(1, 91)), len(active)
# 서버 daily_questions 에 이미 정해진 날짜(2026-12-26 조회) — 지난 날짜 표시와 시즌 질문용
fixed = {'2026-12-18': 22, '2026-12-19': 23, '2026-12-20': 84, '2026-12-21': 85, '2026-12-22': 86, '2026-12-23': 87,
         '2026-12-24': 91, '2026-12-25': 92, '2026-12-26': 90, '2026-12-27': 93, '2026-12-31': 94, '2027-01-01': 95, '2027-01-02': 96}
out = {'base': '2026-01-01', 'active': active, 'q': {str(i): Q[i][:2] for i in ids}, 'fixed': fixed, 'from': '2026-12-18'}
io.open('today/q.js', 'w', encoding='utf-8').write('/* tools/today_build.py 가 만든 파일 — 직접 고치지 않는다 */\nwindow.YL_Q=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('questions', len(ids), 'active', len(active))
for i in (1, 30, 31, 86, 87, 90, 91, 96): print(i, Q[i][0][:9], '|', Q[i][1][:30])
