#!/usr/bin/env python3
"""핀터레스트 일괄 등록용 CSV 생성 (pins/pins.json → pins/bulk/*.csv + 같은 내용을 담은 PNG).
하루 2개(영어 1, 한국어 1), START 날짜부터 90일. PNG는 브라우저에서 CSV 바이트를 그대로 꺼내 쓰기 위한 운반용.
사용: python3 tools/pins_csv.py 2026-12-30
"""
import csv, io, json, sys, hashlib, struct, os, datetime as dt
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
start=dt.date.fromisoformat(sys.argv[1])
pins=json.load(open(os.path.join(ROOT,'pins/pins.json'),encoding='utf-8'))
BOARD={'ko':'대화가 이어지는 질문 90가지 · 한국어','en':'90 Conversation Starters · English'}
KW={'ko':'대화 주제, 소개팅 질문, 연애 질문, 커플 질문, 질문 카드','en':'conversation starters, first date questions, questions to ask, get to know you questions, date night'}
TIME={'ko':'11:00:00','en':'14:00:00'}  # UTC → 한국 20:00 / 미국 동부 09:00
by={(p['lang'],p['n']):p for p in pins}
rows=[]
for n in range(1,91):
    day=start+dt.timedelta(days=n-1)
    for lang in ('ko','en'):
        p=by[(lang,n)]
        assert len(p['title'])<=100, (lang,n,len(p['title']))
        assert len(p['description'])<=500, (lang,n,len(p['description']))
        # 1·2차(1~60번)는 12/29에 이미 올렸으므로 그대로 둔다. 3차(61~90번)부터는 질문별 페이지로 보낸다.
        link=p['link'] if n<=60 else 'https://yeonlink.com/%squestions/q%02d/'%('en/' if lang=='en' else '',n)
        rows.append((n,[p['title'],'https://yeonlink.com/'+p['file'],BOARD[lang],'',p['description'],link,f"{day.isoformat()}T{TIME[lang]}",KW[lang]]))
HEAD=['Title','Media URL','Pinterest board','Thumbnail','Description','Link','Publish date','Keywords']
os.makedirs(os.path.join(ROOT,'pins/bulk'),exist_ok=True)
def emit(name,sel):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator='\n'); w.writerow(HEAD)
    k=0
    for n,r in rows:
        if sel(n): w.writerow(r); k+=1
    data=buf.getvalue().encode('utf-8')
    open(os.path.join(ROOT,'pins/bulk',name+'.csv'),'wb').write(data)
    payload=struct.pack('>I',len(data))+data
    W=256; H=(len(payload)+3*W-1)//(3*W)
    payload+=b'\0'*(W*H*3-len(payload))
    Image.frombytes('RGB',(W,H),payload).save(os.path.join(ROOT,'pins/bulk',name+'.png'),optimize=False)
    print(name,k,'rows',len(data),'bytes','sha256',hashlib.sha256(data).hexdigest()[:16],'png',W,'x',H)
emit('b1',lambda n:n<=30)
emit('b2',lambda n:30<n<=60)
emit('b3',lambda n:n>60)
