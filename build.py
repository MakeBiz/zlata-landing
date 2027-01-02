#!/usr/bin/env python3
"""Сборка сайта zlatapro.com. Без зависимостей.
  python3 build.py            боевая сборка в public/ (страницы с zlata_ok: no не попадают)
  python3 build.py preview    всё вместе в preview/, закрыто от поиска, ссылки относительные
  python3 build.py --force    собрать, даже если public/ правили руками
"""
import json,re,sys,shutil,hashlib,html
from pathlib import Path
R=Path(__file__).parent; S=R/'src'
PREVIEW='preview' in sys.argv; OUT=R/('preview' if PREVIEW else 'public')
D=json.loads((S/'data.json').read_text('utf8')); FAQ=json.loads((S/'faq.json').read_text('utf8'))
SITE=D['site']; C=D['contacts']; e=lambda t:html.escape(t,quote=True)
strip=lambda t:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t))).strip()
MON='января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
def rudate(s): y,m,d=map(int,s.split('-')); return f'{d} {MON[m-1]} {y}'
def money(n): return f'{n:,}'.replace(',','\u00a0')+'\u00a0₽'

def load(p):
    head,body=p.read_text('utf8').split('\n---\n',1)
    m=dict(l.split(': ',1) for l in head.splitlines() if ': ' in l)
    if '\n===FAQ\n' in body:
        body,q=body.split('\n===FAQ\n',1); k='_'+p.stem; FAQ[k]=[l.strip().split('|',1) for l in q.strip().splitlines()]; m['faq']=k
    m['body']=body; m['src']=p.name
    # волна: дата общая, лежит в data.json (wave_date). Пусто: волна ещё не вышла
    if m.get('date')=='wave': m['wave']=True; m['date']=D.get('wave_date') or ('9999-12-31' if not PREVIEW else D['updated'])
    return m
pages=[load(p) for p in sorted((S/'pages').glob('*.html'))]
arts=sorted((load(p) for p in (S/'articles').glob('*.html')),key=lambda a:(a['date'],a.get('top',''),a['url']),reverse=True)
for a in arts: a['art']=True; a['crumb']=a['h1']; a['lead']=''
# на сайт выходит только то, что одобрила Злата и чья дата уже наступила (по Дубаю)
import datetime
TODAY=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=4)).date().isoformat()
held=[x['url'] for x in pages+arts if x['zlata_ok']!='yes']
later=[x['url']+(' с '+x['date'] if x['date']<'9999' else ' (волна, wave_date пустая)') for x in arts if x['zlata_ok']=='yes' and x['date']>TODAY]
if not PREVIEW:
    pages=[x for x in pages if x['zlata_ok']=='yes']; arts=[x for x in arts if x['zlata_ok']=='yes' and x['date']<=TODAY]
def mod(p):
    base=p.get('mod',D['updated'])
    if p.get('art'): return max(p['date'],base)
    return max([base]+[a['date'] for a in arts]) if p['url'] in('/','/stati/') else base
ALL=pages+arts; URLS={x['url'] for x in ALL}

IC={'telegram':'<path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4Z"/>',
'whatsapp':'<path d="M21 11.5a8.5 8.5 0 0 1-12.4 7.6L3 21l1.9-5.6A8.5 8.5 0 1 1 21 11.5Z"/><path d="M9 9c.2 3 3 6 6 6"/>',
'max':'<path d="M4 5h16v11H10l-5 4v-4H4Z"/><path d="M8 9h8M8 12h5"/>',
'phone':'<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2Z"/>',
'email':'<path d="M3 5h18v14H3Z"/><path d="m3 7 9 6 9-6"/>'}
svg=lambda k:f'<svg viewBox="0 0 24 24" aria-hidden="true">{IC[k]}</svg>'
HI='Здравствуйте, Злата! Пишу с сайта.'
from urllib.parse import quote
def ways():
    o=[]
    if C['max']: o.append(('max','MAX','Работает в России без VPN',C['max']))
    if C['telegram']: o.append(('telegram','Telegram','@'+C['telegram'],'https://t.me/'+C['telegram']))
    if C['whatsapp']:
        w=C['whatsapp']; o.append(('whatsapp','WhatsApp',f'+{w[0]} {w[1:4]} {w[4:7]}-{w[7:9]}-{w[9:]}','https://wa.me/'+w))
    if C['phone']: o.append(('phone','Телефон',C['phone'],'tel:'+re.sub(r'[^+\d]','',C['phone'])))
    if C['email']: o.append(('email','Почта',C['email'],'mailto:'+C['email']))
    return o
def way_link(k,base,msg):
    if k in('telegram','whatsapp'): return base+'?text='+quote(msg)
    return base
W=ways(); FIRST=W[0]
ext=lambda k:' target="_blank" rel="noopener"' if k in('telegram','whatsapp','max') else ''

def contact():
    li=''.join(f'<li><a href="{e(b)}" data-goal="{k}_click"{ext(k)}>{svg(k)}<span><b>{n}</b><span>{e(s)}</span></span></a></li>' for k,n,s,b in W)
    btn=''.join(f'<a class="btn{" main" if i==0 else ""}" href="{e(way_link(k,b,HI))}" data-way="{k}" data-base="{e(b)}" data-goal="{k}_click"{ext(k)}>{svg(k)}{n}</a>' for i,(k,n,s,b) in enumerate(x for x in W if x[0]!='phone'))
    return f'''<section class="wrap sec" id="zapis">
  <div class="contact">
    <div>
      <h2>Написать мне</h2>
      <p class="lead">Расскажите в двух словах, что происходит. Я отвечу лично и предложу формат, который подойдёт именно вам.</p>
      <ul class="ways">{li}</ul>
    </div>
    <form class="ask" id="ask">
      <h3>Собрать сообщение</h3>
      <div class="field"><label for="ask-name">Как вас зовут</label><input id="ask-name" class="ym-disable-keys" name="name" type="text" autocomplete="given-name"></div>
      <div class="field"><label for="ask-about">Что происходит, если хочется сказать сразу</label><textarea id="ask-about" class="ym-disable-keys" name="about" placeholder="Пара фраз. Подробности не нужны"></textarea></div>
      <p class="small">Куда отправить: откроется мессенджер с готовым текстом</p>
      <div class="row" style="margin-top:12px">{btn}<button class="btn" type="button" id="ask-copy" data-goal="copy_click">Скопировать текст</button></div>
      <p id="ask-note" role="status"></p>
      <p class="small">Если мессенджер не открывается, скопируйте текст и отправьте его удобным способом. Сайт ничего не сохраняет: текст уходит только туда, куда вы его отправите. <a class="link" href="/politika/">Подробнее</a></p>
    </form>
  </div>
</section>'''
def formats(full=False):
    o=''
    for f in D['formats']:
        p='Бесплатно' if not f['price'] else money(f['price'])+(f' <small>{f["per"]}</small>' if f['per'] else '')
        k,_,_,b=FIRST; h='h2' if full else 'h3'
        o+=f'''<article class="fmt"{f' id="{f["id"]}"' if full else ''}><p class="meta">{f["meta"]}</p><{h}{' style="font-size:23px"' if full else ''}>{f["name"]}</{h}><p>{f["text"]}</p>{f'<p>{f["more"]}</p>' if full else ''}<div class="fmt-foot"><span class="price">{p}</span><a class="btn{" main" if f["price"] else ""}" href="{e(way_link(k,b,f["msg"]))}" data-goal="{k}_click"{ext(k)} aria-label="{f["btn"]}: {f["name"]}">{f["btn"]}</a></div></article>'''
    return f'<div class="fmts">{o}</div>'
def certs():
    return '<div class="dips">'+''.join(f'<a class="dip" href="/assets/img/{i}.webp" data-cap="{e(n)}. {e(s)}"><img src="/assets/img/{i}-s.webp" alt="Сертификат: {e(n)}, {e(s)}" width="560" height="{round(560*h/w)}" loading="lazy"><span><b>{n}</b>{s}</span></a>' for i,n,s,w,h in D['certs'])+'</div>'
def cards(lst): return '<div class="cards">'+''.join(f'<a class="card" href="{a["url"]}"><h3>{a["h1"]}</h3><p>{a["excerpt"]}</p><p class="meta">{a["cat"]} · {a["min"]} мин</p></a>' for a in lst)+'</div>'
CATS=['Обида и предательство','Расставание','Отношения в паре','Семья и родители','Страхи и выбор','Про себя','О методе и психологах']
def library():
    o='<p class="note" style="margin:0 0 8px">'+' · '.join(f'<a href="#t{i}" class="link">{c}</a>' for i,c in enumerate(CATS) if any(a['cat']==c for a in arts))+'</p>'
    for i,c in enumerate(CATS):
        l=[a for a in arts if a['cat']==c]
        if l: o+=f'<h2 id="t{i}" style="margin:44px 0 20px">{c}</h2>{cards(l)}'
    return o
def events():
    o=''
    k,_,_,b=FIRST
    for v in sorted(D['events'],key=lambda v:v['date']):
        y,m,d=map(int,v['date'].split('-')); act='Набор закрыт' if v.get('status')=='closed' else ('Прийти' if v['type']=='razbor' else 'Занять место')
        msg=f'Здравствуйте, Злата! Хочу прийти {d} {MON[m-1]}: {v["title"]}.'
        o+=f'<article class="event" data-date="{v["date"]}"><time datetime="{v["date"]}T{v["time"]}+03:00">{d} {MON[m-1]}<small>{v["time"]} по Москве{" · мало мест" if v.get("status")=="few" else ""}</small></time><div><h3>{e(v["title"])}</h3><p>{e(v["text"])}</p></div>'+(f'<span class="small">{act}</span>' if v.get('status')=='closed' else f'<a class="btn" href="{e(way_link(k,b,msg))}" data-goal="{k}_click"{ext(k)}>{act}</a>')+'</article>'
    none=f'<div class="panel" id="no-events"{" hidden" if D["events"] else ""}><h3>Новые даты сейчас собираются</h3><p>Напишите мне, и я скажу, когда ближайший открытый разбор или группа. Личную встречу можно выбрать в любое удобное время.</p><div class="row"><a class="btn main" href="{e(way_link(k,b,"Здравствуйте, Злата! Подскажите ближайшую дату открытого разбора."))}" data-goal="{k}_click"{ext(k)}>Узнать ближайшую дату</a></div></div>'
    return f'<div id="events">{o}{none}</div>'
def faq(k): return '<div class="faq">'+''.join(f'<details><summary>{q}</summary><div>'+''.join(f'<p>{x}</p>' for x in a.split('|'))+'</div></details>' for q,a in FAQ[k])+'</div>'

NAV=[('/obo-mne/','Обо мне'),('/rasstanovki/','Расстановки'),('/vselenskaya-terapiya/','Вселенская терапия'),('/formaty/','Форматы и цены'),('/raspisanie/','Расписание'),('/stati/','Статьи'),('/kontakty/','Контакты')]
PID=SITE+'/#zlata'
def person():
    p={'@type':'Person','@id':PID,'name':'Злата Нечаева','jobTitle':'Психолог','url':SITE+'/obo-mne/','image':SITE+'/assets/img/zlata.webp','description':'Психолог, 17 лет в психологии. Расстановки и Вселенская терапия онлайн.','knowsAbout':['Расстановки','Вселенская терапия','Метафорические карты','НЛП','Работа с обидой и предательством'],'knowsLanguage':'ru',
     'hasCredential':[{'@type':'EducationalOccupationalCredential','credentialCategory':'certificate','name':f'{n}. {s}'} for _,n,s,_,_ in D['certs']]}
    if C['telegram']: p['sameAs']=['https://t.me/'+C['telegram']]
    return p
def offers(): return [{'@type':'Offer','name':f['name'],'price':str(f['price']),'priceCurrency':'RUB','description':f['meta']+'. '+f['text'],'url':SITE+'/formaty/#'+f['id'],'availability':'https://schema.org/InStock'} for f in D['formats']]
def ld(p):
    u=SITE+p['url']; g=[]
    if p['url']=='/':
        g=[{'@type':'WebSite','@id':SITE+'/#site','url':SITE+'/','name':'Злата Нечаева, психолог','inLanguage':'ru','publisher':{'@id':PID}},person(),
           {'@type':'ProfessionalService','@id':SITE+'/#service','name':'Злата Нечаева, психолог онлайн','url':SITE+'/','image':SITE+'/assets/og.jpg','founder':{'@id':PID},'priceRange':'0-15000 ₽','availableLanguage':'ru','makesOffer':offers()}]
    elif p.get('art'):
        g=[{'@type':'Article','headline':p['h1'][:110],'description':p['desc'],'datePublished':p['date'],'dateModified':mod(p),'inLanguage':'ru','image':SITE+'/assets/og.jpg','mainEntityOfPage':u,'author':{'@type':'Person','@id':PID,'name':'Злата Нечаева','url':SITE+'/obo-mne/','jobTitle':'Психолог'},'publisher':{'@type':'Person','@id':PID,'name':'Злата Нечаева'}}]
    elif p['url']=='/obo-mne/': g=[{'@type':'ProfilePage','url':u,'inLanguage':'ru','mainEntity':{'@id':PID}},person()]
    if p.get('offers') or p.get('service'):
        g+=[{'@type':'Service','name':p.get('service','Встречи с психологом онлайн'),'serviceType':'Психологическая консультация','url':u,'description':p['desc'],'provider':{'@type':'Person','@id':PID,'name':'Злата Нечаева'},'offers':offers()}]
    if p.get('faq'): g.append({'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':strip(a.replace('|',' '))}} for q,a in FAQ[p['faq']]]})
    if p['url']=='/raspisanie/':
        for v in D['events']: g.append({'@type':'Event','name':v['title'],'description':v['text'],'startDate':f'{v["date"]}T{v["time"]}+03:00','eventAttendanceMode':'https://schema.org/OnlineEventAttendanceMode','eventStatus':'https://schema.org/EventScheduled','location':{'@type':'VirtualLocation','url':u},'organizer':{'@type':'Person','name':'Злата Нечаева','url':SITE+'/'},'image':SITE+'/assets/og.jpg'})
    if p['url'] not in('/','/404.html'):
        cr=[('Главная','/')]+([('Статьи','/stati/')] if p.get('art') else [])+[(p['crumb'],p['url'])]
        g.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':strip(n),'item':SITE+x} for i,(n,x) in enumerate(cr)]})
    return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False).replace('</','<\\/')+'</script>' if g else ''

def dash():
    # счётчик кабинета MakeBizDash, работает рядом с Метрикой
    if not D.get('dash_site') or PREVIEW: return ''
    return f'\n<script src="https://makebizdash.com/px/t.js" data-site="{D["dash_site"]}" defer></script>'
def metrika():
    if not D['metrika'] or PREVIEW: return ''
    n=D['metrika']
    # Вебвизор выключен намеренно: люди пишут здесь о личном
    return f'<script>window.ZN_YM={n};(function(m,e,t,r,i,k,a){{m[i]=m[i]||function(){{(m[i].a=m[i].a||[]).push(arguments)}};m[i].l=1*new Date();k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)}})(window,document,"script","https://mc.yandex.ru/metrika/tag.js?id={n}","ym");ym({n},"init",{{clickmap:true,trackLinks:true,accurateTrackBounce:true,referrer:document.referrer,url:location.href,webvisor:false}});</script><noscript><div><img src="https://mc.yandex.ru/watch/{n}" style="position:absolute;left:-9999px" alt=""></div></noscript>'

VER=hashlib.md5((S/'style.css').read_bytes()+(S/'site.js').read_bytes()).hexdigest()[:8]
def page(p):
    b=p['body']
    if p.get('art'):
        rel=p.get('rel','').split(); oth=[a for a in arts if a is not p]; slug=lambda a:a['url'].split('/')[-2]
        more=(sorted([a for a in oth if slug(a) in rel],key=lambda a:rel.index(slug(a)))+[a for a in oth if a['cat']==p['cat'] and slug(a) not in rel]+[a for a in oth if a['cat']!=p['cat'] and slug(a) not in rel])[:3]
        if p.get('faq'): b+='<h2>Частые вопросы</h2></div>{{faq}}<div class="text">'
        b=f'''<div class="wrap"><article class="narrow" style="padding-bottom:40px"><div class="text">{b}</div>
<div class="author"><img src="/assets/img/zlata-440.webp" alt="" width="72" height="72" loading="lazy"><p style="margin:0"><a href="/obo-mne/">Злата Нечаева</a>, психолог. 17 лет в психологии, расстановки и Вселенская терапия онлайн. Статья не заменяет помощь врача.</p></div></article></div>
<section class="wrap sec"><h2 style="margin-bottom:24px">Ещё по теме</h2>{cards(more)}</section>{{{{contact}}}}'''
    if p.get('faq'): b=b.replace('{{faq}}',faq(p['faq']))
    mp=('<h2>Счётчик посещений</h2><p>Сайт использует Яндекс Метрику, чтобы понимать, сколько людей приходит и какие страницы читают. Она ставит файлы cookie. Запись действий на странице (Вебвизор) выключена, а то, что вы пишете в полях, счётчик не видит. Отключить cookie можно в настройках браузера.</p>'+('<p>Сайт использует собственный счётчик статистики: он записывает адрес страницы, источник перехода, рекламные метки и тип устройства. Также он записывает переходы по внешним ссылкам, время на странице, язык и часовой пояс, и хранит в браузере случайный номер посетителя. Имена, телефоны и текст из форм он не собирает.</p>' if D.get('dash_site') else '') if D['metrika'] else '<h2>Счётчики</h2><p>Счётчиков посещений и рекламных меток на сайте нет.</p>')
    for k,v in {'{{contact}}':contact,'{{formats}}':formats,'{{formats:full}}':lambda:formats(True),'{{certs}}':certs,'{{events}}':events,'{{posts:3}}':lambda:cards(arts[:3]),'{{posts:99}}':library,'{{metrika_policy}}':lambda:mp,'{{operator}}':lambda:e(D['operator']+(', '+D['operator_details'] if D['operator_details'] else ''))}.items():
        if k in b: b=b.replace(k,v())
    if p.get('h1'):
        cr='<a href="/">Главная</a> / '+('<a href="/stati/">Статьи</a>' if p.get('art') else p.get('crumb',''))
        meta=f'<p class="note">{p["cat"]} · {p["min"]} {"минуты" if p["min"] in ("2","3","4") else "минут"} чтения · <time datetime="{p["date"]}">{rudate(p["date"])}</time></p>' if p.get('art') else ''
        b=(f'<div class="wrap crumbs">{cr}</div>' if p['url']!='/404.html' else '<div style="height:40px"></div>')+f'<div class="wrap page"><div{" class=narrow" if p.get("art") or p.get("short") else ""}><h1>{p["h1"]}</h1>{meta}'+(f'<p class="lead">{p["lead"]}</p>' if p.get('lead') else '')+(f'<p class="short">{p["short"]}</p>' if p.get('short') else '')+'</div></div>'+b
    nav=''.join(f'<a href="{u}"{" aria-current=page" if u==p["url"] or (u=="/stati/" and p.get("art")) else ""}>{n}</a>' for u,n in NAV if u in URLS)
    z='#zapis' if 'id="zapis"' in b else '/kontakty/#zapis'
    robots='noindex,follow' if (p.get('noindex') or PREVIEW) else 'index,follow,max-snippet:-1,max-image-preview:large'
    ver=''.join(f'<meta name="{n}" content="{D[k]}">' for n,k in(('yandex-verification','yandex_verification'),('google-site-verification','google_verification')) if D[k])
    canon='' if p['url']=='/404.html' else f'<link rel="canonical" href="{SITE}{p["url"]}">'
    pre='<link rel="preload" as="image" href="/assets/img/zlata-m.webp" media="(max-width:780px)">' if p['url']=='/' else ''
    # пока в Timeweb включён SPA Fallback, неверный адрес отдаёт главную: уводим на страницу «не найдено»
    guard='<script>if(!/^\\/(index\\.html)?$/.test(location.pathname))location.replace("/404.html")</script>' if p['url']=='/' and not PREVIEW else ''
    h=f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">{guard}
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["desc"])}">
<meta name="robots" content="{robots}">
{canon}{ver}
<meta property="og:type" content="{'article' if p.get('art') else 'website'}"><meta property="og:locale" content="ru_RU"><meta property="og:site_name" content="Злата Нечаева, психолог">
<meta property="og:title" content="{e(p["title"])}"><meta property="og:description" content="{e(p["desc"])}"><meta property="og:url" content="{SITE}{p["url"]}">
<meta property="og:image" content="{SITE}/assets/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F8F8F6" media="(prefers-color-scheme:light)"><meta name="theme-color" content="#131614" media="(prefers-color-scheme:dark)"><meta name="format-detection" content="telephone=no">
<link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/literata-cyrillic-wght-normal.woff2" crossorigin><link rel="preload" as="font" type="font/woff2" href="/assets/fonts/golos-text-cyrillic-wght-normal.woff2" crossorigin>{pre}
<link rel="stylesheet" href="/assets/style.css?v={VER}">
{ld(p)}{dash()}
</head>
<body>
<a class="skip" href="#main">К содержанию</a>
<header class="head"><div class="wrap">
<a class="brand" href="/">Злата Нечаева<span>Психолог, онлайн</span></a>
<button class="btn burger" id="burger" type="button" aria-expanded="false" aria-controls="nav">Меню</button>
<nav class="nav" id="nav" aria-label="Разделы">{nav}<a class="btn main" href="{z}" data-goal="cta_click">Записаться</a></nav>
</div></header>
<main id="main">{'<p class="panel small" style="border-radius:0;text-align:center;padding:10px 16px">Черновик. Новый текст от имени Златы, на сайт попадёт после её «да»</p>' if PREVIEW and p['zlata_ok']!='yes' else ''}
{b}
</main>
<footer class="foot"><div class="wrap">
<div class="foot-in">
<div><b>Злата Нечаева</b><p class="small" style="margin-top:8px">Психолог. Расстановки, Вселенская терапия, НЛП. Онлайн из любой точки мира.</p></div>
<nav aria-label="О работе">{''.join(f'<a href="{u}">{n}</a>' for u,n in NAV[:4] if u in URLS)}</nav>
<nav aria-label="Остальное">{''.join(f'<a href="{u}">{n}</a>' for u,n in NAV[4:] if u in URLS)}<a href="/politika/">Конфиденциальность</a></nav>
</div>
<div class="legal small"><p>{D["disclaimer"]}</p><p>{D["crisis"]}</p><p>© {D["updated"][:4]} Злата Нечаева</p></div>
</div></footer>
<div class="bar"><a class="btn" href="/formaty/">Цены</a><a class="btn main" href="{z}" data-goal="cta_click">Записаться</a></div>
{'<div class="cookie" id="cookie" hidden><p>Сайт считает посещения через Яндекс Метрику и использует cookie. <a class="link" href="/politika/">Подробнее</a></p><button class="btn main" type="button">Понятно</button></div>' if D['metrika'] and not PREVIEW else ''}
<script src="/assets/site.js?v={VER}" defer></script>
{metrika()}
</body>
</html>
'''
    # ссылки на ещё не одобренные страницы превращаются в обычный текст
    def fix(m):
        u=m.group(1).split('#')[0]
        return m.group(0) if not u.startswith('/') or u in URLS or u.startswith('/assets') else m.group(2)
    h=re.sub(r'<p class="note"><a class="link" href="(/[^"]*)">[^<]*</a></p>',lambda m:m.group(0) if m.group(1) in URLS else '',h)
    h=re.sub(r'(<p class="note">)Отдельно о методе[^<]*<a class="link" href="(/[^"]*)">.*?</p>',lambda m:m.group(0) if m.group(2) in URLS else '',h)
    h=re.sub(r' · <a class="link" href="(/[^"]*)">[^<]*</a>',lambda m:m.group(0) if m.group(1) in URLS else '',h)
    h=re.sub(r' <a class="link" href="(/stati/[^"]+)">[^<]*</a></p>',lambda m:m.group(0) if m.group(1) in URLS else '</p>',h)
    h=re.sub(r'<a(?: class="link")? href="([^"]+)">([^<]*)</a>',fix,h)
    h=re.sub(r'(?<=\d) (?=\d{3}(?:\s|\u00a0)₽)|(?<=\d) (?=₽)','\u00a0',h)
    if PREVIEW:
        h=h.replace('<link rel="icon" href="/favicon.ico" sizes="32x32">','').replace('</title>','</title>\n<meta name="claude:search" content="Черновик сайта психолога: главная, форматы и цены, расстановки, статьи, расписание, контакты. Светлый спокойный дизайн с тёмно-зелёным акцентом, есть тёмная тема.">',1)
        depth=p['url'].strip('/').count('/')+(1 if p['url'].strip('/') and not p['url'].endswith('.html') else 0); up='../'*depth or './'
        def rel(m):
            a,u=m.group(1),m.group(2)
            path,_,hsh=u.partition('#')
            if path.endswith('/'): path+='index.html'
            return f'{a}="{up}{path.lstrip("/")}{"#"+hsh if hsh else ""}"'
        h=re.sub(r'\b(href|src|srcset)="(/[^"/][^"]*|/)"',rel,h)
    return h

# защита от потери ручных правок
man=S/'.built.json'
def snap(root): return {str(f.relative_to(root)):hashlib.md5(f.read_bytes()).hexdigest() for f in sorted(root.rglob('*')) if f.is_file()}
if not PREVIEW and man.exists() and '--force' not in sys.argv:
    old=json.loads(man.read_text()); cur=snap(OUT); ch=[k for k in cur if cur[k]!=old.get(k)]+[k for k in old if k not in cur]
    if ch: sys.exit('СТОП: папку public/ правили руками: '+', '.join(ch)+'\nПеренесите правки в src/, потом запустите python3 build.py --force')
if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(S/'static',OUT)
(OUT/'assets/style.css').write_text((S/'style.css').read_text('utf8'),'utf8'); (OUT/'assets/site.js').write_text((S/'site.js').read_text('utf8'),'utf8')
for p in ALL:
    f=OUT/(p['url'].lstrip('/')+('' if p['url'].endswith('.html') else 'index.html')); f.parent.mkdir(parents=True,exist_ok=True); f.write_text(page(p),'utf8')
if not PREVIEW:
    MOVE={'about.html':'/obo-mne/','formats.html':'/formaty/','schedule.html':'/raspisanie/','articles.html':'/stati/','contacts.html':'/kontakty/'}
    MOVE.update({a['old']:a['url'] for a in arts if a.get('old')})
    for o,u in MOVE.items(): (OUT/o).write_text(f'<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Страница переехала</title><link rel="canonical" href="{SITE}{u}"><meta http-equiv="refresh" content="0;url={u}"></head><body><p>Страница переехала: <a href="{u}">{SITE}{u}</a></p></body></html>\n','utf8')
    idx=[p for p in ALL if not p.get('noindex')]
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{SITE}{p["url"]}</loc><lastmod>{mod(p)}</lastmod></url>\n' for p in sorted(idx,key=lambda p:p['url']))+'</urlset>\n','utf8')
    BOTS='GPTBot OAI-SearchBot ChatGPT-User ClaudeBot Claude-User Claude-SearchBot PerplexityBot Perplexity-User Google-Extended Applebot-Extended Bingbot YandexBot YandexAdditional GigaBot'.split()
    (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\n\n# Нейросети и поиск: можно читать и цитировать\n'+''.join(f'User-agent: {b}\n' for b in BOTS)+f'Allow: /\n\nSitemap: {SITE}/sitemap.xml\n','utf8')
    fm='\n'.join(f'- {f["name"]}: {strip(f["meta"])}. {"Бесплатно" if not f["price"] else money(f["price"]).replace(chr(160)," ")+(" "+f["per"] if f["per"] else "")}. {f["text"]}' for f in D['formats'])
    ln='\n'.join(f'- [{p.get("crumb") or "Главная"}]({SITE}{p["url"]}): {p["desc"]}' for p in idx)
    head=f'# Злата Нечаева, психолог\n\n> Психолог, 17 лет в психологии. Расстановки и Вселенская терапия, онлайн на русском языке из любой точки мира.\n\nДанные сайта на {rudate(D["updated"])}\n\n## Форматы и цены\n{fm}\n\n## Важно\n{D["disclaimer"]}\n\n## Страницы\n{ln}\n\n## Запись\n'+'\n'.join(f'- {n}: {b}' for _,n,_,b in W)+'\n'
    (OUT/'llms.txt').write_text(head,'utf8')
    full=head
    for p in idx:
        t=page(p); t=re.search(r'<main id="main">(.*?)</main>',t,re.S).group(1); t=re.sub(r'<section class="wrap sec" id="zapis">.*?</section>','',t,flags=re.S)
        t=re.sub(r'<h([1-3])[^>]*>(.*?)</h\1>',lambda m:'\n\n'+'#'*(int(m.group(1))+1)+' '+strip(m.group(2))+'\n',t,flags=re.S); t=re.sub(r'<li[^>]*>','\n- ',t); t=re.sub(r'</(p|div|summary|tr|blockquote)>','\n',t)
        t=html.unescape(re.sub(r'<[^>]+>','',t)); t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n\n',t).strip()
        full+=f'\n---\n{SITE}{p["url"]}\n\n{t}\n'
    (OUT/'llms-full.txt').write_text(full,'utf8')
    if D['indexnow_key']: (OUT/(D['indexnow_key']+'.txt')).write_text(D['indexnow_key'])
    man.write_text(json.dumps(snap(OUT),ensure_ascii=False,indent=0),'utf8')
print(f'{"Превью" if PREVIEW else "Боевая сборка"}: страниц {len(ALL)} в {OUT.name}/'+('' if PREVIEW else f'. Ждут «да» Златы: {", ".join(held) or "нет"}. Ждут даты: {", ".join(later) or "нет"}'))
