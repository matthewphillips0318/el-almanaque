import datetime as dt, json, html, urllib.request, re, pathlib
from zoneinfo import ZoneInfo
from xml.etree import ElementTree as ET
D=dt.datetime.now(ZoneInfo('America/New_York')).date(); root=pathlib.Path('.')
s=(root/'template.html').read_text(); e=lambda x:html.escape(str(x))
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'LaGacetaMatutina/0.3 (personal daily reader)','Accept':'application/json, application/rss+xml, */*'}),timeout=25) as r:return r.read()
def j(url):return json.loads(fetch(url))
def section(id,heading,fn,link):
    global s
    try: body=fn()
    except Exception as ex:
        print(id,repr(ex)); body=f'<p>Daily source temporarily unavailable.</p><p><a href="{link}">Read at the source</a></p>'
    s=re.sub(r'(<section id="'+id+r'">).*?</section>',lambda m:m[1]+f'<h2>{heading}</h2>'+body+'</section>',s,flags=re.S)
def orthodox():
    a=j(f'https://orthocal.info/api/gregorian/{D.year}/{D.month}/{D.day}/'); names=(a.get('saints') or [])+(a.get('feasts') or []); readings=a.get('readings') or []
    return '<div class="kicker">New Calendar</div><div class="ornament">☦</div>'+''.join('<p>'+e(n)+'</p>' for n in names[:12])+ '<p>'+e(' · '.join(x for x in (a.get('fast_level_desc'),a.get('fast_exception_desc')) if x))+'</p>'+''.join('<p>'+e(r.get('display',''))+' '+e(r.get('source',''))+'</p>' for r in readings)+ '<p><a href="https://www.oca.org/readings/'+D.strftime('%Y/%m/%d')+'">Full readings at OCA</a> · <a href="https://orthocal.info/">Orthocal</a></p>'
def weather():
    p=j('https://api.weather.gov/points/41.0998,-80.6495')['properties']; a=j(p['forecast'])['properties']['periods']; return ''.join('<h3>'+e(x['name'])+' · '+e(x['temperature'])+'°'+e(x['temperatureUnit'])+'</h3><p>'+e(x['detailedForecast'])+'</p>' for x in a[:10])+ '<p><a href="https://weather.gov/">National Weather Service</a></p>'
def news():
    a=ET.fromstring(fetch('https://www.wkbn.com/feed/')); items=a.findall('./channel/item')[:8]; assert items
    return ''.join('<h3><a href="'+e(x.findtext('link'))+'">'+e(x.findtext('title'))+'</a></h3><p class="muted">WKBN</p>' for x in items)
def history():
    a=j(f'https://en.wikipedia.org/api/rest_v1/feed/onthisday/events/{D.month:02}/{D.day:02}')['events']; return ''.join('<h3>'+e(x['year'])+'</h3><p>'+e(x['text'])+'</p>' for x in a[:6])+'<p><a href="https://en.wikipedia.org/wiki/'+D.strftime('%B_')+str(D.day)+'">Wikipedia contributors</a> · CC BY-SA</p>'
import extras
section('fe','Calendario ortodoxo',orthodox,'https://www.oca.org/readings');section('weather','El tiempo',weather,'https://weather.gov/');section('local','Noticias locales',news,'https://www.wkbn.com/');section('history','Efemérides',lambda:extras.history(j,D),'https://en.wikipedia.org/')
from editorial import LESSONS,FATHERS,LETTERS,NATURE,ART
n=(D-dt.date(2026,12,9)).days

def spanish():
    title,grammar,reading,translation,vocab,question,answer,comp,solution=LESSONS[n%len(LESSONS)]
    words=vocab.split('|'); word,meaning=words[0].split(': ',1)
    return f'<div class="kicker">Lección {n%len(LESSONS)+1} · A1–A2</div><h3>{e(title)}</h3><p class="drop" lang="es">{e(reading)}</p><details><summary>English translation</summary><p>{e(translation)}</p></details><h3>Palabra del día</h3><div class="word">{e(word)}</div><p>{e(meaning)}</p><h3>Vocabulario</h3>'+''.join('<p>'+e(w)+'</p>' for w in words)+f'<h3>Gramática</h3><p>{e(grammar)}</p><p>{e(question)}</p><details><summary>Respuesta</summary>{e(answer)}</details><h3>Comprensión</h3><p>{e(comp)}</p><details><summary>Respuesta</summary>{e(solution)}</details>'
def literary(items):
    author,title,quote=items[n%len(items)]; return f'<h3>{e(title)}</h3><blockquote>{e(quote).replace(chr(10),"<br>")}</blockquote><p class="muted">{e(author)} · {e(title)} · excerpt</p>'
def natural():
    title,body=NATURE[n%len(NATURE)]; return f'<h3>{e(title)}</h3><p class="drop">{e(body)}</p>'
def art():
    from urllib.parse import quote
    title,body,term=ART[n%len(ART)]; return f'<h3>{e(title)}</h3><p class="drop">{e(body)}</p><p><a href="https://commons.wikimedia.org/wiki/Special:MediaSearch?type=image&amp;search={quote(term)}">Explore examples at Wikimedia Commons</a></p>'
import sources

def spanish_combined():
    import study
    body=study.lesson(D)
    try: body+='<h3>Lectura literaria · avanzada</h3>'+sources.book(fetch,D,[('Miguel de Cervantes','Don Quijote',2000,'es')])
    except Exception as ex: print('Spanish literature',repr(ex))
    return body
section('spanish','Lengua española',spanish_combined,'https://www.gutenberg.org/browse/languages/es')
section('fathers','Los Padres de la Iglesia',lambda:sources.book(fetch,D,[('Augustine','Confessions',3296,'en')]),'https://www.gutenberg.org/ebooks/3296')
section('letters','Letras',lambda:sources.book(fetch,D,[('Jane Austen','Pride and Prejudice',1342,'en'),('Charles Dickens','A Christmas Carol',46,'en'),('Robert Louis Stevenson','Treasure Island',120,'en')]),'https://www.gutenberg.org/')
def nature_with_fallback():
    try: return sources.nature(j,D)
    except Exception as ex:
        print('NASA nature',repr(ex)); return natural()+'<p class="muted">Editorial reserve selection</p>'
def art_with_fallback():
    try: return sources.art(j,D)
    except Exception as ex:
        print('Museum art',repr(ex)); return art()+'<p class="muted">Editorial reserve selection</p>'
section('nature','Historia natural',nature_with_fallback,'https://images.nasa.gov/')
section('art','Arte y cultura',art_with_fallback,'https://www.artic.edu/collection')
section('sky','El cielo de hoy',lambda:extras.sky(D),'https://gml.noaa.gov/grad/solcalc/')
section('valley','Historia del Valle',lambda:extras.valley(j,D),'https://www.loc.gov/pictures/search/?q=Youngstown%20Ohio')
import study
section('games','Pasatiempos',lambda:study.games(D),'https://en.wikipedia.org/wiki/Sudoku')
months='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(); days='Lunes Martes Miércoles Jueves Viernes Sábado Domingo'.split(); date=f'{days[D.weekday()]}, {D.day} de {months[D.month-1]} de {D.year}'
s=s.replace('Martes, 8 de diciembre de 2026',date).replace('Año I · Núm. 1',f'Edición · {D.isoformat()}').replace('<p class="notice">Edición de muestra · Prototype edition · Live feeds not connected</p>','')
archive=root/'archive';archive.mkdir(exist_ok=True); (archive/(str(D)+'.html')).write_text(s.replace('</nav>','<a href="../index.html">Hoy</a></nav>')); links=''.join(f'<p><a href="archive/{p.name}">{p.stem}</a></p>' for p in sorted(archive.glob('*.html'),reverse=True)); s=s.replace('</nav>','<a href="#archivo">Archivo</a></nav>').replace('<footer>','<section id="archivo"><h2>Archivo</h2>'+links+'</section><footer>');(root/'index.html').write_text(s)
