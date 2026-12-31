# -*- coding: utf-8 -*-
"""질문 모음 페이지 만들기: questions/index.html(한국어), en/questions/index.html(영어).
today/q.js(= tools/today_build.py 결과)의 순환 질문 90개를 그대로 쓴다. 사용: python3 tools/questions_build.py
"""
import io, json, re, html, os
D = json.loads(re.search(r'window\.YL_Q=(\{.*\});', io.open('today/q.js', encoding='utf-8').read(), re.S).group(1))
ids = D['active']
CSS = io.open('today/index.html', encoding='utf-8').read().split('<style>')[1].split('</style>')[0]
EXTRA = """
.ql{list-style:none;margin:26px 0 0;padding:0;display:grid;gap:8px;counter-reset:q}
.ql li{counter-increment:q;display:flex;gap:14px;align-items:baseline;background:rgba(255,255,255,.66);border:1px solid rgba(255,255,255,.88);border-radius:18px;padding:13px 16px;font-size:16px;font-weight:500}
.ql li a{text-decoration:none;flex:1}
.ql li a:hover{text-decoration:underline;text-decoration-color:var(--dot);text-underline-offset:3px}
.ql li::before{content:counter(q);flex:none;min-width:1.9em;font-size:13px;font-weight:700;color:var(--violet);font-variant-numeric:tabular-nums}
.mid{margin:22px 0;background:var(--violet-deep);color:#fff;border-radius:24px;padding:22px 20px;text-align:center}
.mid p{margin:0 0 14px;font-family:var(--f-display);font-weight:600;font-size:20px;line-height:1.35;text-wrap:balance}
.mid .cta{background:#fff;color:var(--ink)}
.mid .cta:hover{background:#fff}
.how{margin:18px 0 0;padding:0 0 0 1.1em;color:var(--muted);font-size:15.5px}
.how li{margin:0 0 6px}
"""
T = {
 'ko': dict(lang='ko', path='questions/', other='en/questions/', otherlabel='English', otherhl='en', brand='연링크',
   title='대화가 이어지는 질문 90가지 · 소개팅·썸에서 물어보기 좋은 질문 | 연링크',
   desc='처음 만난 사람, 소개팅, 썸, 연인과 나누기 좋은 질문 90가지. 연링크 앱에서 매일 하나씩 열리는 오늘의 질문을 한곳에 모았어요.',
   eyebrow='질문 모음', h1='대화가 이어지는<br>질문 90가지',
   lead='연링크 앱에서 매일 하나씩 열리는 ‘오늘의 질문’을 모았어요. 처음 만난 사람, 소개팅, 썸, 오래된 연인 누구와도 꺼내기 좋은 질문들이에요.',
   howh='이렇게 써 보세요', how=['하루에 하나만 골라서 서로 답해 보세요. 한 번에 여러 개를 묻는 것보다 하나를 길게 이야기하는 쪽이 대화가 잘 이어져요.','내 답을 먼저 말한 뒤에 물어보세요. 연링크도 내 답을 먼저 남겨야 다른 사람의 답이 열려요.','정답이 있는 질문이 아니에요. 답이 짧아도 “왜요?” 한마디면 이야기가 이어져요.'],
   listh='질문 90가지', mid='오늘의 질문에 지금 답해 보세요', midbtn='오늘의 질문 답하기 →', today='https://yeonlink.com/today/',
   nexth='근처 사람들은 뭐라고 답했을까요?', nextp='연링크 앱에서는 같은 질문에 답한 근처 사람들의 답을 읽고, 마음에 닿는 답에 고리를 걸어 대화를 시작해요.', get='앱 받기',
   home='연링크 홈', mag='연링크 매거진', priv='개인정보처리방침', privurl='https://yeonlink.com/privacy.html', terms='이용약관', foot='© 2026 ELMO COMPANY. 연링크는 만 19세 이상만 이용할 수 있어요.', idx=0),
 'en': dict(lang='en', path='en/questions/', other='questions/', otherlabel='한국어', otherhl='ko', brand='',
   title='90 questions that keep a conversation going · first dates and getting to know someone | Yeonlink',
   desc='90 conversation starters for first dates, new matches and long-time partners: the daily questions from the Yeonlink app, collected in one place.',
   eyebrow='Question list', h1='90 questions that keep<br>a conversation going',
   lead='These are the daily questions from the Yeonlink app, one opened each day. They work with someone you just met, on a first date, or with a partner you have known for years.',
   howh='How to use them', how=['Pick one a day and both answer it. One question talked through beats ten asked in a row.','Give your own answer first, then ask. Yeonlink works the same way: you see other people\u2019s answers after you leave yours.','None of these has a right answer. If a reply is short, a simple \u201cwhy?\u201d keeps it going.'],
   listh='The 90 questions', mid='Answer today\u2019s question now', midbtn='Answer today\u2019s question \u2192', today='https://yeonlink.com/today/?lang=en',
   nexth='What did people near you say?', nextp='In the Yeonlink app you read answers from people nearby who answered the same question, and start a conversation by linking with the one that speaks to you.', get='Get the app',
   home='Yeonlink home', mag='Yeonlink magazine', priv='Privacy policy', privurl='https://yeonlink.com/en.html', terms='Terms', foot='\u00a9 2026 ELMO COMPANY. Yeonlink is for adults only (19+ in Korea, 18+ elsewhere).', idx=1),
}
STORES = io.open('today/index.html', encoding='utf-8').read().split('<div class="stores">')[1].split('</div>\n    </div>')[0]
STORES = STORES.replace('id="ios" ', '').replace('id="and" href="https://play.google.com/store/apps/details?id=kr.yeongyeolgori.app"', 'href="https://play.google.com/store/apps/details?id=kr.yeongyeolgori.app&amp;referrer=utm_source%3Dyeonlink.com%26utm_medium%3Dweb%26utm_campaign%3Dquestions"')
def page(t):
    e = html.escape
    qs = [D['q'][str(i)][t['idx']] for i in ids]
    def lis(a, b): return '\n'.join('    <li><a href="https://yeonlink.com/%sq%02d/">%s</a></li>' % (t['path'], a + k + 1, e(q)) for k, q in enumerate(qs[a:b]))
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": re.sub('<br>', ' ', t['h1']), "numberOfItems": len(qs),
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": q} for i, q in enumerate(qs)]}
    url = 'https://yeonlink.com/' + t['path']
    return f'''<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="apple-itunes-app" content="app-id=6832917150">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(t['title'])}</title>
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="ko" href="https://yeonlink.com/questions/">
<link rel="alternate" hreflang="en" href="https://yeonlink.com/en/questions/">
<link rel="alternate" hreflang="x-default" href="https://yeonlink.com/en/questions/">
<meta name="description" content="{e(t['desc'])}">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://yeonlink.com/img/og.jpg">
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
<!-- tools/questions_build.py 가 만든 파일 — 직접 고치지 않는다 -->
<header class="wrap">
  <div class="bar">
    <a class="word" href="https://yeonlink.com/{'en/' if t['lang']=='en' else ''}" aria-label="Yeonlink">Yeonlink<i>.</i><small>{t['brand']}</small></a>
    <nav>
      <a class="lang" href="https://yeonlink.com/{t['other']}" hreflang="{t['otherhl']}">{t['otherlabel']}</a>
      <a class="pill" href="https://yeonlink.com/go/?c=questions">{t['get']}</a>
    </nav>
  </div>
</header>
<main class="wrap">
  <p class="eyebrow">{t['eyebrow']}</p>
  <h1>{t['h1']}</h1>
  <p class="lead">{e(t['lead'])}</p>
  <section class="sec" style="margin-top:30px">
    <h2>{t['howh']}</h2>
    <ul class="how">
{chr(10).join('      <li>%s</li>' % e(x) for x in t['how'])}
    </ul>
  </section>
  <section class="sec">
    <h2>{t['listh']}</h2>
    <ol class="ql">
{lis(0, 30)}
    </ol>
    <div class="mid"><p>{t['mid']}</p><a class="cta" href="{t['today']}">{t['midbtn']}</a></div>
    <ol class="ql" style="counter-reset:q 30;margin-top:0">
{lis(30, 60)}
    </ol>
    <div class="mid"><p>{t['mid']}</p><a class="cta" href="{t['today']}">{t['midbtn']}</a></div>
    <ol class="ql" style="counter-reset:q 60;margin-top:0">
{lis(60, 90)}
    </ol>
  </section>
  <div class="next">
    <h2>{t['nexth']}</h2>
    <p>{e(t['nextp'])}</p>
    <div class="stores">{STORES}</div>
  </div>
</main>
<footer class="wrap">
  <nav>
    <a href="https://yeonlink.com/{'en/' if t['lang']=='en' else ''}">{t['home']}</a>
    <a href="{t['today']}">{t['midbtn'].replace(' →','')}</a>
    <a href="https://yeonlink.com/blog/">{t['mag']}</a>
    <a href="{t['privurl']}">{t['priv']}</a>
    <a href="https://yeonlink.com/terms.html">{t['terms']}</a>
  </nav>
  <div>{t['foot']}</div>
</footer>
</body>
</html>
'''
for k, t in T.items():
    os.makedirs(t['path'], exist_ok=True)
    io.open(t['path'] + 'index.html', 'w', encoding='utf-8').write(page(t))
    print(t['path'], 'ok')
