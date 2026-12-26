# -*- coding: utf-8 -*-
"""핀터레스트·SNS용 질문 카드 만들기: pins/en/qNN.jpg, pins/ko/qNN.jpg (1000x1500) + pins/pins.json(제목·설명·링크).
today/q.js 의 순환 질문 90개를 쓴다. 사용: python3 tools/pins_build.py   (헤드리스 크롬 필요)
"""
import io, json, re, os, html
from playwright.sync_api import sync_playwright
D = json.loads(re.search(r'window\.YL_Q=(\{.*\});', io.open('today/q.js', encoding='utf-8').read(), re.S).group(1))
ids = D['active']
PAL = [('#E3DCFF', '#D5EAFB', '#F7DDD5'), ('#D5EAFB', '#DAEEE4', '#E3DCFF'), ('#F7DDD5', '#E3DCFF', '#D5EAFB'), ('#DAEEE4', '#D5EAFB', '#F7DDD5')]
TPL = '''<!doctype html><html lang="%(lang)s"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&family=Fredoka:wght@500;600;700&family=Jua&family=Noto+Sans+KR:wght@500;700;800&display=swap">
<style>
*{box-sizing:border-box}html,body{margin:0}
body{width:1000px;height:1500px;overflow:hidden;background:#F3F1EE;color:#2B2740;font-family:Inter,"Noto Sans KR",sans-serif;position:relative;word-break:keep-all;overflow-wrap:anywhere}
.b{position:absolute;border-radius:50%%;filter:blur(90px);opacity:.95}
.b1{width:760px;height:760px;right:-240px;top:-220px;background:%(c1)s}
.b2{width:820px;height:820px;left:-320px;top:420px;background:%(c2)s}
.b3{width:700px;height:700px;right:-260px;bottom:-260px;background:%(c3)s}
.in{position:absolute;inset:0;padding:96px 88px 88px;display:flex;flex-direction:column}
.eye{display:flex;align-items:center;gap:14px;font-size:30px;font-weight:700;color:#5C478B;letter-spacing:.01em}
.eye::before{content:"";width:16px;height:16px;border-radius:50%%;background:#8668BB}
.q{flex:1;display:flex;align-items:center}
.q h1{margin:0;font-family:Fredoka,"Jua","Noto Sans KR",sans-serif;font-weight:600;font-size:%(fs)spx;line-height:1.22;letter-spacing:-.015em;text-wrap:balance}
.cta{display:inline-flex;align-items:center;align-self:flex-start;height:92px;padding:0 44px;border-radius:999px;background:#2B2740;color:#fff;font-size:32px;font-weight:700;margin-bottom:54px}
.ft{display:flex;align-items:baseline;justify-content:space-between;border-top:2px solid rgba(43,39,64,.12);padding-top:34px}
.w{font-family:Fredoka,sans-serif;font-weight:600;font-size:50px;letter-spacing:-.02em}.w i{font-style:normal;color:#8668BB}
.u{font-size:28px;font-weight:600;color:#64626E}
</style></head><body><div class="b b1"></div><div class="b b2"></div><div class="b b3"></div>
<div class="in"><div class="eye">%(eye)s</div><div class="q"><h1>%(q)s</h1></div><div class="cta">%(cta)s</div>
<div class="ft"><span class="w">Yeonlink<i>.</i></span><span class="u">yeonlink.com/today</span></div></div></body></html>'''
L = {'en': dict(eye='Conversation starter %d / 90', cta='What would you say?', idx=1), 'ko': dict(eye='대화가 이어지는 질문 %d / 90', cta='당신의 답은?', idx=0)}
def fs(q, lang):
    n = len(q) * (1.75 if lang == 'ko' else 1)
    return 104 if n <= 34 else 92 if n <= 52 else 80 if n <= 72 else 70
meta = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_context(viewport={'width': 1000, 'height': 1500}, device_scale_factor=1).new_page()
    for lang, t in L.items():
        os.makedirs('pins/' + lang, exist_ok=True)
        for n, i in enumerate(ids, 1):
            q = D['q'][str(i)][t['idx']]; c = PAL[n % 4]
            pg.set_content(TPL % dict(lang=lang, c1=c[0], c2=c[1], c3=c[2], fs=fs(q, lang), eye=t['eye'] % n, q=html.escape(q), cta=t['cta']), wait_until='load')
            if n == 1: pg.wait_for_timeout(1500)
            pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(60)
            f = 'pins/%s/q%02d.jpg' % (lang, n); pg.screenshot(path=f, type='jpeg', quality=88)
            if lang == 'en':
                meta.append(dict(n=n, lang='en', file=f, title=q[:100], link='https://yeonlink.com/today/?lang=en',
                    description='Conversation starter %d of 90. A question for a first date, a new match, or someone you have known for years. Answer today\'s question and make your own answer card at yeonlink.com/today. More questions: yeonlink.com/en/questions/  #conversationstarters #firstdatequestions #questionstoask #gettoknowyou #datenight' % n,
                    alt='Text card: ' + q))
            else:
                meta.append(dict(n=n, lang='ko', file=f, title=q[:100], link='https://yeonlink.com/today/',
                    description='대화가 이어지는 질문 %d/90. 소개팅, 썸, 오래된 연인 누구와도 꺼내기 좋은 질문이에요. 오늘의 질문에 답하고 내 답 카드를 만들어 보세요: yeonlink.com/today  질문 모음: yeonlink.com/questions/  #대화주제 #소개팅질문 #썸질문 #커플질문 #오늘의질문' % n,
                    alt='글 카드: ' + q))
    b.close()
io.open('pins/pins.json', 'w', encoding='utf-8').write(json.dumps(meta, ensure_ascii=False, indent=0))
print('pins', len(meta))
