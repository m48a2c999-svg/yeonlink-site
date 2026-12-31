# -*- coding: utf-8 -*-
"""질문별 페이지 만들기: questions/qNN/index.html(한국어) + en/questions/qNN/index.html(영어), 90개씩.
질문 원문은 today/q.js(= tools/today_build.py 결과), 설명·이어서 물어보기는 tools/questions_notes.txt.
사용: python3 tools/question_pages_build.py   (저장소 맨 위에서)
질문 은행이나 notes 를 바꾸면 다시 돌리고, 사이트맵 줄(끝에 출력)도 맞춘다.
"""
import io, json, re, html, os, sys
from urllib.parse import quote

D = json.loads(re.search(r'window\.YL_Q=(\{.*\});', io.open('today/q.js', encoding='utf-8').read(), re.S).group(1))
IDS = D['active']
N = len(IDS)
TODAY_HTML = io.open('today/index.html', encoding='utf-8').read()
CSS = TODAY_HTML.split('<style>')[1].split('</style>')[0]
STORES = TODAY_HTML.split('<div class="stores">')[1].split('</div>\n    </div>')[0]
STORES = STORES.replace('id="ios" ', '').replace(
    'id="and" href="https://play.google.com/store/apps/details?id=kr.yeongyeolgori.app"',
    'href="https://play.google.com/store/apps/details?id=kr.yeongyeolgori.app&amp;referrer=utm_source%3Dyeonlink.com%26utm_medium%3Dweb%26utm_campaign%3Dquestion"')

THEME = {  # 주제 이름 (한국어, 영어)
    'day': ('일상', 'Everyday life'), 'place': ('동네·장소', 'Places'), 'food': ('음식', 'Food'),
    'taste': ('취향', 'Taste'), 'people': ('사람·관계', 'People'), 'self': ('나', 'About you'),
    'memory': ('추억', 'Memories'), 'plan': ('계획·상상', 'Plans and what-ifs'), 'love': ('연애', 'Romance'),
}
NOTES = {}
for ln in io.open('tools/questions_notes.txt', encoding='utf-8'):
    ln = ln.rstrip('\n')
    if not ln or ln.startswith('#'):
        continue
    p = ln.split('|')
    assert len(p) == 6, ln[:40]
    n = int(p[0])
    fk, fe = p[3].split('^'), p[5].split('^')
    assert p[1] in THEME and len(fk) == 3 and len(fe) == 3 and p[2] and p[4], n
    NOTES[n] = dict(theme=p[1], why=(p[2], p[4]), fu=(fk, fe))
assert sorted(NOTES) == list(range(1, N + 1)), sorted(set(range(1, N + 1)) - set(NOTES))

EXTRA = """
.acts{display:flex;gap:10px;flex-wrap:wrap;margin-top:24px}
.fu{list-style:none;margin:0;padding:0;display:grid;gap:8px;counter-reset:f}
.fu li{counter-increment:f;display:flex;gap:14px;align-items:baseline;background:rgba(255,255,255,.66);border:1px solid rgba(255,255,255,.88);border-radius:18px;padding:13px 16px;font-size:16.5px;font-weight:500}
.fu li::before{content:counter(f);flex:none;min-width:1.2em;font-size:13px;font-weight:700;color:var(--violet)}
.tip{margin:14px 4px 0;color:var(--muted);font-size:15px}
.pin{margin:0;display:flex;flex-direction:column;align-items:center}
.pin img{display:block;width:min(100%,320px);height:auto;border-radius:24px;box-shadow:0 30px 70px -34px rgba(46,33,71,.6);background:#efe9ff}
.pin figcaption{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin-top:16px}
.pin .cta{min-height:46px;padding:0 20px;font-size:15px}
.rel{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.rel a{display:block;background:rgba(255,255,255,.62);border:1px solid rgba(255,255,255,.85);border-radius:18px;padding:13px 16px;font-size:15.5px;font-weight:500;text-decoration:none}
.rel a:hover{border-color:var(--dot)}
.pn{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:34px}
.pn a{display:block;background:#fff;border:1px solid var(--line);border-radius:20px;padding:14px 16px;text-decoration:none;font-size:15px;font-weight:600;line-height:1.4}
.pn a:hover{border-color:var(--dot)}
.pn small{display:block;font-size:12.5px;font-weight:700;color:var(--violet);margin-bottom:4px}
.pn a.nx{text-align:right}
@media (max-width:420px){.pn{grid-template-columns:1fr}.pn a.nx{text-align:left}.acts .cta{flex:1 1 auto}}
"""

T = {
 'ko': dict(i=0, lang='ko', base='questions/', otherlabel='English', otherhl='en', brand='연링크', home='https://yeonlink.com/',
   title='{q} · 이어서 물어볼 질문 3가지 | 연링크', eyebrow='질문 {n} / {N} · {theme}',
   answer='이 질문에 답하고 카드 만들기 →', allbtn='질문 90가지 모두 보기', all='https://yeonlink.com/questions/',
   today='https://yeonlink.com/today/?q={n}', fuh='이어서 물어보기',
   tip='내 답을 먼저 말한 뒤에 물어보세요. 한 번에 여러 개를 묻기보다 하나를 길게 이야기하는 쪽이 대화가 잘 이어져요.',
   cardh='질문 카드', cardalt='질문 카드: {q}', pinbtn='핀터레스트에 저장', savebtn='이미지 저장',
   relh='비슷한 질문 · {theme}', prev='이전 질문', next='다음 질문',
   nexth='근처 사람들은 뭐라고 답했을까요?', nextp='연링크 앱에서는 같은 질문에 답한 근처 사람들의 답을 읽고, 마음에 닿는 답에 고리를 걸어 대화를 시작해요.', get='앱 받기',
   fhome='연링크 홈', ftoday='오늘의 질문', ftodayurl='https://yeonlink.com/today/', mag='연링크 매거진', priv='개인정보처리방침', privurl='https://yeonlink.com/privacy.html', terms='이용약관',
   foot='© 2026 ELMO COMPANY. 연링크는 만 19세 이상만 이용할 수 있어요.', crumb='대화가 이어지는 질문 90가지', descfu=' 이어서 물어보기: '),
 'en': dict(i=1, lang='en', base='en/questions/', otherlabel='한국어', otherhl='ko', brand='', home='https://yeonlink.com/en/',
   title='{q} · 3 follow-up questions | Yeonlink', eyebrow='Question {n} of {N} · {theme}',
   answer='Answer this and make a card \u2192', allbtn='See all 90 questions', all='https://yeonlink.com/en/questions/',
   today='https://yeonlink.com/today/?lang=en&amp;q={n}', fuh='Ask next',
   tip='Give your own answer first, then ask. One question talked through beats several asked in a row.',
   cardh='Question card', cardalt='Question card: {q}', pinbtn='Save to Pinterest', savebtn='Save image',
   relh='More like this · {theme}', prev='Previous', next='Next',
   nexth='What did people near you say?', nextp='In the Yeonlink app you read answers from people nearby who answered the same question, and start a conversation by linking with the one that speaks to you.', get='Get the app',
   fhome='Yeonlink home', ftoday='Today\u2019s question', ftodayurl='https://yeonlink.com/today/?lang=en', mag='Yeonlink magazine', priv='Privacy policy', privurl='https://yeonlink.com/en.html', terms='Terms',
   foot='\u00a9 2026 ELMO COMPANY. Yeonlink is for adults only (19+ in Korea, 18+ elsewhere).', crumb='90 questions that keep a conversation going', descfu=' Ask next: '),
}

def slug(n): return 'q%02d' % n
def qtext(n, i): return D['q'][str(IDS[n - 1])][i]
def related(n):
    th = NOTES[n]['theme']
    same = [m for m in range(1, N + 1) if NOTES[m]['theme'] == th]
    k = same.index(n)
    out = [same[(k + d) % len(same)] for d in range(1, len(same))]
    return out[:4]

def page(n, t):
    e = html.escape
    i = t['i']
    q = qtext(n, i)
    note = NOTES[n]
    theme = THEME[note['theme']][i]
    why, fus = note['why'][i], note['fu'][i]
    url = 'https://yeonlink.com/%s%s/' % (t['base'], slug(n))
    img = 'https://yeonlink.com/pins/%s/%s.jpg' % (t['lang'], slug(n))
    title = t['title'].format(q=q)
    if len(title) > 72:  # 긴 질문은 꼬리말을 줄인다
        title = q + (' | 연링크' if t['lang'] == 'ko' else ' | Yeonlink')
    desc = why + t['descfu'] + ' '.join(fus)
    if len(desc) > 158:
        desc = desc[:157].rstrip() + '…'
    pv, nx = (n - 2) % N + 1, n % N + 1
    pinurl = 'https://www.pinterest.com/pin/create/button/?url=%s&media=%s&description=%s' % (quote(url, safe=''), quote(img, safe=''), quote(q, safe=''))
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Yeonlink", "item": t['home']},
              {"@type": "ListItem", "position": 2, "name": t['crumb'], "item": t['all']},
              {"@type": "ListItem", "position": 3, "name": q, "item": url}]},
          {"@context": "https://schema.org", "@type": "Article", "headline": q, "description": desc, "image": img, "inLanguage": t['lang'],
           "mainEntityOfPage": url, "author": {"@type": "Organization", "name": "Yeonlink"},
           "publisher": {"@type": "Organization", "name": "Yeonlink", "logo": {"@type": "ImageObject", "url": "https://yeonlink.com/img/icon-600.png"}}}]
    rel = '\n'.join('      <li><a href="https://yeonlink.com/%s%s/">%s</a></li>' % (t['base'], slug(m), e(qtext(m, i))) for m in related(n))
    return f'''<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="apple-itunes-app" content="app-id=6832917150">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="ko" href="https://yeonlink.com/questions/{slug(n)}/">
<link rel="alternate" hreflang="en" href="https://yeonlink.com/en/questions/{slug(n)}/">
<link rel="alternate" hreflang="x-default" href="https://yeonlink.com/en/questions/{slug(n)}/">
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(q)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1000">
<meta property="og:image:height" content="1500">
<meta property="og:site_name" content="연링크 Yeonlink">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F3F1EE">
<link rel="icon" type="image/png" href="https://yeonlink.com/img/favicon.png">
<link rel="apple-touch-icon" href="https://yeonlink.com/img/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Fredoka:wght@500;600;700&family=Jua&family=Noto+Sans+KR:wght@400;500;700;800;900&display=swap">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}</script>
<style>{CSS}{EXTRA}</style>
</head>
<body>
<!-- tools/question_pages_build.py 가 만든 파일 — 직접 고치지 않는다 -->
<header class="wrap">
  <div class="bar">
    <a class="word" href="{t['home']}" aria-label="Yeonlink">Yeonlink<i>.</i><small>{t['brand']}</small></a>
    <nav>
      <a class="lang" href="https://yeonlink.com/{T['en' if t['lang'] == 'ko' else 'ko']['base']}{slug(n)}/" hreflang="{t['otherhl']}">{t['otherlabel']}</a>
      <a class="pill" href="https://yeonlink.com/go/?c=question">{t['get']}</a>
    </nav>
  </div>
</header>
<main class="wrap">
  <p class="eyebrow">{e(t['eyebrow'].format(n=n, N=N, theme=theme))}</p>
  <h1>{e(q)}</h1>
  <p class="lead">{e(why)}</p>
  <div class="acts">
    <a class="cta" href="{t['today'].format(n=n)}">{t['answer']}</a>
    <a class="cta ghost" href="{t['all']}">{t['allbtn']}</a>
  </div>
  <section class="sec">
    <h2>{t['fuh']}</h2>
    <ol class="fu">
{chr(10).join('      <li>%s</li>' % e(x) for x in fus)}
    </ol>
    <p class="tip">{e(t['tip'])}</p>
  </section>
  <section class="sec">
    <h2>{t['cardh']}</h2>
    <figure class="pin">
      <img src="{img}" alt="{e(t['cardalt'].format(q=q))}" width="1000" height="1500" loading="lazy" decoding="async">
      <figcaption>
        <a class="cta" href="{e(pinurl)}" target="_blank" rel="noopener">{t['pinbtn']}</a>
        <a class="cta ghost" href="{img}" download="yeonlink-{slug(n)}.jpg">{t['savebtn']}</a>
      </figcaption>
    </figure>
  </section>
  <section class="sec">
    <h2>{e(t['relh'].format(theme=theme))}</h2>
    <ul class="rel">
{rel}
    </ul>
  </section>
  <nav class="pn" aria-label="{t['prev']} / {t['next']}">
    <a href="https://yeonlink.com/{t['base']}{slug(pv)}/" rel="prev"><small>← {t['prev']}</small>{e(qtext(pv, i))}</a>
    <a class="nx" href="https://yeonlink.com/{t['base']}{slug(nx)}/" rel="next"><small>{t['next']} →</small>{e(qtext(nx, i))}</a>
  </nav>
  <div class="next">
    <h2>{t['nexth']}</h2>
    <p>{e(t['nextp'])}</p>
    <div class="stores">{STORES}</div>
  </div>
</main>
<footer class="wrap">
  <nav>
    <a href="{t['home']}">{t['fhome']}</a>
    <a href="{t['ftodayurl']}">{t['ftoday']}</a>
    <a href="{t['all']}">{t['crumb']}</a>
    <a href="https://yeonlink.com/blog/">{t['mag']}</a>
    <a href="{t['privurl']}">{t['priv']}</a>
    <a href="https://yeonlink.com/terms.html">{t['terms']}</a>
  </nav>
  <div>{t['foot']}</div>
</footer>
</body>
</html>
'''

count = 0
for k, t in T.items():
    for n in range(1, N + 1):
        d = '%s%s/' % (t['base'], slug(n))
        os.makedirs(d, exist_ok=True)
        io.open(d + 'index.html', 'w', encoding='utf-8').write(page(n, t))
        count += 1
print('pages', count)
if '--sitemap' in sys.argv:
    day = sys.argv[sys.argv.index('--sitemap') + 1]
    for n in range(1, N + 1):
        for t in T.values():
            print('  <url><loc>https://yeonlink.com/%s%s/</loc><lastmod>%s</lastmod></url>' % (t['base'], slug(n), day))
