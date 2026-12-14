// en/index.html(영어) → 해외 언어 소개 페이지. 사용법: node tools/build_langs.js [언어코드...]
// 번역은 tools/i18n/<code>.json. 영어 문장 → 번역 문장 표. 빠진 문장이 있으면 멈춘다.
// 같이 하는 일: 한국어·영어 페이지의 언어 선택과 hreflang 을 전체 언어로 맞추고 sitemap.xml 을 갱신한다.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const BASE = 'https://yeonlink.com';
const ALL = fs.readdirSync(path.join(__dirname, 'i18n')).filter(f => f.endsWith('.json')).map(f => JSON.parse(fs.readFileSync(path.join(__dirname, 'i18n', f), 'utf8')));
const ORDER = ['es', 'pt-BR', 'fr', 'de', 'it', 'nl', 'pl', 'tr', 'id', 'zh-Hant', 'vi', 'th', 'ms', 'fil'];
ALL.sort((a, b) => ORDER.indexOf(a.code) - ORDER.indexOf(b.code));
const PAGES = [{ code: 'ko', path: '', hreflang: 'ko', label: '한국어' }, { code: 'en', path: 'en', hreflang: 'en', label: 'English' }, ...ALL];
const urlOf = p => `${BASE}/${p.path ? p.path + '/' : ''}`;
const KEEP = new Set([...PAGES.map(p => p.label), 'Yeonlink', '.', '한국어', 'English', 'App Store', 'Google Play', 'M', 'S', '1', '3', '20', 'km', '≈1 km', '30°', '0', '18', '+', '2', '24', 'h', 'KRW', 'Plus', 'Yeonlink Plus', '₩3,000', '₩9,900', '₩24,900', '₩39,900', 'help@yeonlink.com', 'Instagram', 'ELMO COMPANY', '·', '+82-2-3482-2701', '2F, 410 Sangdo-ro, Dongjak-gu, Seoul 07040, Republic of Korea']);

const hreflangBlock = () => PAGES.map(p => `<link rel="alternate" hreflang="${p.hreflang}" href="${urlOf(p)}">`).join('\n') + `\n<link rel="alternate" hreflang="x-default" href="${BASE}/en/">`;
const selectHtml = cur => `<select id="lang" class="langsel" aria-label="${cur.selLabel || 'Language'}">${PAGES.map(p => `<option value="${p.code}"${p.code === cur.code ? ' selected' : ''}>${p.label}</option>`).join('')}</select>`;
const routeJs = `({${PAGES.map(p => `'${p.code}':'/${p.path ? p.path + '/' : ''}'`).join(',')}})[v]||'/'`;

function commonPatch(html, cur) {
  // hreflang 전체 세트
  html = html.replace(/(<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n?)+/, hreflangBlock() + '\n');
  // 언어 선택
  html = html.replace(/<select id="lang" class="langsel"[^>]*>[\s\S]*?<\/select>/, selectHtml(cur));
  html = html.replace(/location\.href = v==='en' \? '\/en\/' : '\/';/, 'location.href = ' + routeJs + ';');
  html = html.replace(/location\.href = \(\{[^}]*\}\)\[v\]\|\|'\/';/, 'location.href = ' + routeJs + ';');
  return html;
}

(async () => {
  const want = process.argv.slice(2);
  const enSrc = fs.readFileSync(path.join(root, 'en', 'index.html'), 'utf8');
  const b = await chromium.launch();
  for (const tr of ALL) {
    if (want.length && !want.includes(tr.code)) continue;
    const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
    await p.route('**/*', r => { const u = r.request().url(); if (u.startsWith('file:') || u.startsWith('data:')) r.continue(); else r.abort(); });
    const tmp = path.join(root, `_${tr.code}_build.html`);
    // 스크립트가 돌지 않게 막고 정적 문장만 바꾼다
    fs.writeFileSync(tmp, enSrc.replace(/<script(?![^>]*application\/ld\+json)[^>]*>[\s\S]*?<\/script>/g, m => '<!--SCRIPT' + Buffer.from(m).toString('base64') + '-->'));
    await p.goto('file://' + tmp);
    const res = await p.evaluate(({ text, attr, keep }) => {
      const miss = [];
      const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: n => { if (!n.nodeValue.trim()) return 2; if (n.parentElement.closest('style,svg,#trackA,#trackB,#qtext,#qday')) return 2; return 1; } });
      const nodes = []; let n; while ((n = w.nextNode())) nodes.push(n);
      for (const node of nodes) {
        const raw = node.nodeValue, t = raw.trim();
        if (Object.prototype.hasOwnProperty.call(text, t)) node.nodeValue = raw.replace(t, text[t]);
        else if (!keep.includes(t)) miss.push(t);
      }
      document.querySelectorAll('[alt],[aria-label],[title],[placeholder]').forEach(e => ['alt', 'aria-label', 'title', 'placeholder'].forEach(a => {
        const v = e.getAttribute(a); if (!v || !v.trim()) return;
        if (Object.prototype.hasOwnProperty.call(attr, v)) e.setAttribute(a, attr[v]); else if (!keep.includes(v)) miss.push('@' + a + ': ' + v);
      }));
      document.querySelectorAll('[data-ko]').forEach(e => e.removeAttribute('data-ko'));
      const q = document.getElementById('qtext'); if (q) q.textContent = '';
      return { html: '<!doctype html>\n' + document.documentElement.outerHTML, miss };
    }, { text: tr.text, attr: tr.attr, keep: [...KEEP] });
    await p.close(); fs.unlinkSync(tmp);
    if (res.miss.length) { console.error(`[${tr.code}] 번역 없음 ${res.miss.length}개:\n  ` + res.miss.join('\n  ')); process.exitCode = 1; continue; }
    let html = res.html.replace(/<!--SCRIPT([A-Za-z0-9+/=]+)-->/g, (m, b64) => Buffer.from(b64, 'base64').toString());
    const rep = (a, bb) => { if (!html.includes(a)) throw new Error(`[${tr.code}] 찾지 못함: ` + a.slice(0, 80)); html = html.split(a).join(bb); };
    const esc = s => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
    // 언어·메타
    html = html.replace('<html lang="en" data-page-lang="en">', `<html lang="${tr.code}" data-page-lang="${tr.code}">`);
    html = html.replace(/<title>[^<]*<\/title>/, `<title>${esc(tr.meta.title)}</title>`);
    html = html.replace(/<meta name="description" content="[^"]*">/, `<meta name="description" content="${esc(tr.meta.description)}">`);
    html = html.replace(/<meta property="og:title" content="[^"]*">/, `<meta property="og:title" content="${esc(tr.meta.ogTitle)}">`);
    html = html.replace(/<meta property="og:description" content="[^"]*">/, `<meta property="og:description" content="${esc(tr.meta.ogDescription)}">`);
    html = html.replace(/<meta name="keywords" content="[^"]*">/, `<meta name="keywords" content="${esc(tr.meta.keywords)}">`);
    rep('<link rel="canonical" href="https://yeonlink.com/en/">', `<link rel="canonical" href="${urlOf(tr)}">`);
    rep('<meta property="og:url" content="https://yeonlink.com/en/">', `<meta property="og:url" content="${urlOf(tr)}">`);
    rep('<meta property="og:locale" content="en_US">', `<meta property="og:locale" content="${tr.ogLocale}">`);
    // 구조화 데이터: 앱 정보 + 화면의 FAQ
    html = html.replace(/<script type="application\/ld\+json">(\{"@context":"https:\/\/schema\.org","@type":"MobileApplication"[\s\S]*?)<\/script>/, (m, j) => {
      const ld = JSON.parse(j); ld.description = tr.meta.appDescription; ld.url = urlOf(tr); ld.inLanguage = tr.code;
      return '<script type="application/ld+json">' + JSON.stringify(ld) + '</script>';
    });
    const strip = s => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').trim();
    const faq = [...html.matchAll(/<details[^>]*><summary[^>]*>([\s\S]*?)<\/summary><p[^>]*>([\s\S]*?)<\/p><\/details>/g)].map(m => ({ '@type': 'Question', name: strip(m[1]), acceptedAnswer: { '@type': 'Answer', text: strip(m[2]) } }));
    if (faq.length < 5) throw new Error('FAQ 를 찾지 못함');
    html = html.replace(/<script type="application\/ld\+json">\{"@context":"https:\/\/schema\.org","@type":"FAQPage"[\s\S]*?<\/script>/, '<script type="application/ld+json">' + JSON.stringify({ '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: faq }) + '</script>');
    // 움직이는 부분(답변 칩·질문 타자·거리 그림·복사 안내·날짜)
    rep("var LANGS=['ko','en','ja','vi'], lang='ko';", `var LANGS=['ko','en','ja','vi'${tr.code === 'vi' ? '' : `,'${tr.code}'`}], lang='ko';`);
    rep("if (l!=='ko'&&l!=='en') l='ko';", "if (LANGS.indexOf(l)<0) l='ko';");
    const addL = Object.entries(tr.L).map(([k, v]) => `L[${JSON.stringify(k)}][${JSON.stringify(tr.code)}]=${JSON.stringify(v)};`).join('');
    html = html.replace(/(var L=\{[\s\S]*?\};\n)/, `$1  ${addL}\n`);
    rep("lang==='vi'? dd+'/'+m : en[m-1]+' '+dd;", "lang==='vi'? dd+'/'+m : lang==='en'? en[m-1]+' '+dd : new Intl.DateTimeFormat(lang,{month:'short',day:'numeric',timeZone:'UTC'}).format(new Date(Date.UTC(2026,m-1,dd)));");
    html = html.replace(/(var messages=\{\n)/, `$1    ${JSON.stringify(tr.code)}:${JSON.stringify(tr.msg)},\n`);
    // 글꼴
    const LATIN = ['es', 'pt-BR', 'id', 'ms', 'fil', 'fr', 'de', 'it', 'nl', 'pl', 'tr'];
    let css = '';
    if (LATIN.includes(tr.code)) css = `html[lang="${tr.code}"]{--f-kr:Inter,"Helvetica Neue",Arial,sans-serif}html[lang="${tr.code}"] .big{line-height:1.04;font-size:clamp(34px,5.6vw,80px)}`;
    if (tr.code === 'th') css = `html[lang="th"]{--f-kr:"Noto Sans Thai",sans-serif;--f-body:Inter,"Noto Sans Thai",sans-serif;--f-display:"Noto Sans Thai",sans-serif}html[lang="th"] .big{line-height:1.25;font-size:clamp(32px,5.2vw,76px)}html[lang="th"] .mega,html[lang="th"] .mega2,html[lang="th"] .word{line-height:1.2}`;
    if (tr.code === 'zh-Hant') css = `html[lang="zh-Hant"]{--f-kr:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;--f-body:Inter,"Noto Sans TC","PingFang TC",sans-serif;--f-display:"Noto Sans TC","PingFang TC",sans-serif}html[lang="zh-Hant"] .big{font-size:clamp(34px,5.6vw,80px)}`;
    if (tr.code === 'vi') css = `html[lang="vi"] .big{line-height:1.08}`;
    css += `html[lang="${tr.code}"] .mega .line{padding-top:.2em}`;   // 대문자 위 악센트·성조 표시가 잘리지 않게
    if (tr.code === 'vi') css += `html[lang="vi"] .mega{line-height:1;text-transform:none}`;
    html = html.replace('</head>', `<style>${css}</style>\n</head>`);
    const fontAdd = { th: '&amp;family=Noto+Sans+Thai:wght@400;500;700;900', 'zh-Hant': '&amp;family=Noto+Sans+TC:wght@400;500;700;900' }[tr.code];
    if (fontAdd) html = html.replace('&amp;display=swap"', fontAdd + '&amp;display=swap"');
    { const me = tr.text['Me']; const a = "ctx.font='700 '+(me*0.8)+'px \"Noto Sans KR\", sans-serif'; ctx.textBaseline='middle'; ctx.fillText('Me',cx,cx+1);";
      rep(a, `ctx.font='700 '+(me*${me.length > 2 ? 0.5 : 0.75})+'px sans-serif'; ctx.textBaseline='middle'; ctx.fillText(${JSON.stringify(me)},cx,cx+1);`); }
    html = html.replace('</body>', "<script>(function(){var h=document.getElementById('h-hero');if(!h)return;function fit(){h.style.fontSize='';var r=1;h.querySelectorAll('.line').forEach(function(l){if(l.scrollWidth>l.clientWidth+1)r=Math.min(r,l.clientWidth/l.scrollWidth)});if(r<1)h.style.fontSize=(parseFloat(getComputedStyle(h).fontSize)*r*0.97)+'px'}fit();if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit);addEventListener('resize',fit)})();</script>" + '\n</body>');
    html = commonPatch(html, { ...tr, selLabel: tr.attr.Language });
    // 남은 한글 확인(스크립트 안 사전 제외)
    const visible = html.replace(/<(script|style)[\s\S]*?<\/(script|style)>/g, '').replace(/<!--[\s\S]*?-->/g, '').replace(/<option[^>]*>한국어<\/option>/, '');
    const ko = visible.match(/[가-힣]+/g);
    if (ko) console.warn(`[${tr.code}] 화면에 남은 한글: ${[...new Set(ko)].slice(0, 10).join(', ')}`);
    fs.mkdirSync(path.join(root, tr.path), { recursive: true });
    fs.writeFileSync(path.join(root, tr.path, 'index.html'), html);
    console.log(`[${tr.code}] ${tr.path}/index.html`);
  }
  await b.close();
  if (process.exitCode) return;
  // 한국어·영어 페이지도 언어 선택·hreflang 을 전체로
  for (const pg of PAGES.slice(0, 2)) {
    const f = path.join(root, pg.path, 'index.html'); let h = fs.readFileSync(f, 'utf8');
    h = commonPatch(h, pg); fs.writeFileSync(f, h);
  }
  // 사이트맵
  const sm = path.join(root, 'sitemap.xml'); let s = fs.readFileSync(sm, 'utf8');
  for (const tr of ALL) { const u = urlOf(tr); if (!s.includes(`<loc>${u}</loc>`)) s = s.replace('</urlset>', `  <url><loc>${u}</loc><lastmod>${new Date().toISOString().slice(0,10)}</lastmod></url>\n</urlset>`); }
  fs.writeFileSync(sm, s);
  console.log('한국어·영어 언어 선택/hreflang, sitemap.xml 갱신');
})();
