import datetime as dt, json, html, urllib.request, re, pathlib
from zoneinfo import ZoneInfo
from xml.etree import ElementTree as ET
D=dt.datetime.now(ZoneInfo('America/New_York')).date(); root=pathlib.Path('.')
s=(root/'template.html').read_text(); e=lambda x:html.escape(str(x))
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ElAlmanaque/1.0 (personal daily reader)','Accept':'application/json, application/rss+xml, */*'}),timeout=25) as r:return r.read()
def j(url):return json.loads(fetch(url))
def section(id,heading,fn,link):
    global s
    try: body=fn()
    except Exception as ex:
        print(id,repr(ex)); body=f'<p>Daily source temporarily unavailable.</p><p><a href="{link}">Read at the source</a></p>'
    s=re.sub(r'(<section id="'+id+r'">).*?</section>',lambda m:m[1]+f'<h2>{heading}</h2>'+body+'</section>',s,flags=re.S)
def orthodox():
    a=j(f'https://orthocal.info/api/gregorian/{D.year}/{D.month}/{D.day}/'); names=a.get('saints',[])+a.get('feasts',[]); readings=a.get('readings',[])
    return '<div class="kicker">New Calendar</div><div class="ornament">☦</div>'+''.join('<p>'+e(n)+'</p>' for n in names[:12])+ '<p>'+e(a.get('fast_level_desc',''))+' · '+e(a.get('fast_exception_desc',''))+'</p>'+''.join('<p>'+e(r.get('display',''))+' '+e(r.get('source',''))+'</p>' for r in readings)+ '<p><a href="https://www.oca.org/readings">Full readings at OCA</a> · <a href="https://orthocal.info/">Orthocal</a></p>'
def weather():
    p=j('https://api.weather.gov/points/41.0998,-80.6495')['properties']; a=j(p['forecast'])['properties']['periods']; return ''.join('<h3>'+e(x['name'])+' · '+e(x['temperature'])+'°'+e(x['temperatureUnit'])+'</h3><p>'+e(x['detailedForecast'])+'</p>' for x in a[:10])+ '<p><a href="https://weather.gov/">National Weather Service</a></p>'
def news():
    a=ET.fromstring(fetch('https://www.wkbn.com/feed/')); items=a.findall('./channel/item')[:8]; assert items
    return ''.join('<h3><a href="'+e(x.findtext('link'))+'">'+e(x.findtext('title'))+'</a></h3><p class="muted">WKBN</p>' for x in items)
def history():
    a=j(f'https://en.wikipedia.org/api/rest_v1/feed/onthisday/events/{D.month:02}/{D.day:02}')['events']; return ''.join('<h3>'+e(x['year'])+'</h3><p>'+e(x['text'])+'</p>' for x in a[:6])+'<p><a href="https://en.wikipedia.org/wiki/'+D.strftime('%B_')+str(D.day)+'">Wikipedia contributors</a> · CC BY-SA</p>'
section('fe','Calendario ortodoxo',orthodox,'https://www.oca.org/readings');section('weather','El tiempo',weather,'https://weather.gov/');section('local','Noticias locales',news,'https://www.wkbn.com/');section('history','Efemérides',history,'https://en.wikipedia.org/')
months='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(); days='Lunes Martes Miércoles Jueves Viernes Sábado Domingo'.split(); date=f'{days[D.weekday()]}, {D.day} de {months[D.month-1]} de {D.year}'
s=s.replace('Martes, 8 de diciembre de 2026',date).replace('Año I · Núm. 1',f'Edición · {D.isoformat()}').replace('Edición de muestra · Prototype edition · Live feeds not connected','Daily sources update automatically · Spanish, literature, patristics, nature and art remain sample selections for now.')
archive=root/'archive';archive.mkdir(exist_ok=True); (archive/(str(D)+'.html')).write_text(s.replace('</nav>','<a href="../index.html">Hoy</a></nav>')); links=''.join(f'<p><a href="archive/{p.name}">{p.stem}</a></p>' for p in sorted(archive.glob('*.html'),reverse=True)); s=s.replace('</nav>','<a href="#archivo">Archivo</a></nav>').replace('<footer>','<section id="archivo"><h2>Archivo</h2>'+links+'</section><footer>');(root/'index.html').write_text(s)
