import datetime as dt, math, html, urllib.parse, re
from zoneinfo import ZoneInfo
E=lambda x:html.escape(str(x),quote=True)
def sky(d):
    # NOAA approximate solar equations, evaluated at local noon.
    g=2*math.pi/365*(d.timetuple().tm_yday-1)
    eq=229.18*(.000075+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g))
    dec=.006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)+.000907*math.sin(2*g)-.002697*math.cos(3*g)+.00148*math.sin(3*g)
    lat=math.radians(41.0998); ha=math.degrees(math.acos((math.cos(math.radians(90.833))/(math.cos(lat)*math.cos(dec)))-math.tan(lat)*math.tan(dec)))
    offset=dt.datetime.combine(d,dt.time(12),ZoneInfo('America/New_York')).utcoffset().total_seconds()/60
    noon=720-4*(-80.6495)-eq+offset
    fmt=lambda m: (dt.datetime.combine(d,dt.time())+dt.timedelta(minutes=round(m))).strftime('%I:%M %p').lstrip('0')
    age=((d-dt.date(2000,1,6)).days+.25)%29.530588; phase=['New moon','Waxing crescent','First quarter','Waxing gibbous','Full moon','Waning gibbous','Last quarter','Waning crescent'][round(age/29.530588*8)%8]
    return f'<p>Amanecer · {fmt(noon-4*ha)}<br>Mediodía solar · {fmt(noon)}<br>Ocaso · {fmt(noon+4*ha)}<br>Daylight · {round(8*ha)//60} h {round(8*ha)%60} min</p><h3>{phase}</h3><p>Approximate lunar illumination: {(1-math.cos(2*math.pi*age/29.530588))*50:.0f}%.</p><p class="muted">Calculated for Youngstown; approximate local times and lunar phase. <a href="https://gml.noaa.gov/grad/solcalc/calcdetails.html">Solar calculation method</a></p>'
def history(j,d):
    data=j(f'https://en.wikipedia.org/api/rest_v1/feed/onthisday/events/{d.month:02}/{d.day:02}')['events']; chosen=[]
    for lo,hi in [(-9999,499),(500,1499),(1500,1799),(1800,1899),(1900,1949),(1950,2100)]:
        rows=[x for x in data if lo<=x['year']<=hi]; preferred=[x for x in rows if not re.search(r'killed|massacre|crash|bombing|shooting|disaster|attack',x['text'],re.I)]; rows=preferred or rows
        if rows: chosen.append(rows[d.toordinal()%len(rows)])
    return ''.join(f'<h3>{E(x["year"])}</h3><p>{E(x["text"])}</p>' for x in chosen)+'<p><a href="https://en.wikipedia.org/wiki/'+d.strftime('%B_')+str(d.day)+'">Wikipedia contributors</a> · CC BY-SA</p>'

# Independent reserve: original summaries with links to reference articles.
_RESERVE = [
('The founding of Youngstown','John Young acquired land in the Western Reserve in 1796. The settlement that grew along the Mahoning River eventually took his name.','Youngstown,_Ohio'),
('The Western Reserve','Northeastern Ohio was once part of Connecticut’s Western Reserve. Surveyed townships and settlement from New England helped shape the region.','Connecticut_Western_Reserve'),
('The Pennsylvania and Ohio Canal','The canal connected the Ohio and Pennsylvania canal systems through the Mahoning Valley, providing a transport route before railroads became dominant.','Pennsylvania_and_Ohio_Canal'),
('Mill Creek Park','Established in 1891 through the efforts of Volney Rogers, Mill Creek Park preserved a landscape of ravines, streams and woodland amid an industrializing city.','Mill_Creek_Park'),
('Idora Park','Youngstown’s amusement park opened in 1899 and became a regional recreation destination. A major fire in 1984 preceded its closure that year.','Idora_Park_(Youngstown)'),
('The steel industry','Youngstown Sheet and Tube was founded in 1900 and became a major producer of steel. Its operations helped define the industrial landscape of the Mahoning Valley.','Youngstown_Sheet_and_Tube'),
('Black Monday','On September 19, 1977, Youngstown Sheet and Tube announced the closure of much of its Campbell Works. The announcement marked a turning point in the valley’s industrial history.','Youngstown,_Ohio'),
('The Butler Institute','Founded by Joseph G. Butler Jr., the Butler Institute of American Art opened in 1919. Its collection focuses on American art.','Butler_Institute_of_American_Art'),
('Lanterman’s Mill','The historic gristmill in Mill Creek Park dates to the 1840s. Its water-powered machinery recalls the valley’s agricultural economy before the rise of heavy industry.','Mill_Creek_Park'),
('Warren and the Packard brothers','The Packard automobile originated in Warren, Ohio, where James Ward Packard and William Doud Packard helped establish the enterprise that bore their surname.','Packard'),
('The 1916 steel strike','A strike at Youngstown Sheet and Tube in 1916 culminated in serious unrest in East Youngstown, later renamed Campbell.','Campbell,_Ohio'),
('The Mahoning River','The Mahoning River flows through the industrial communities of northeastern Ohio and western Pennsylvania before joining the Shenango River to form the Beaver River.','Mahoning_River'),
]
def valley(j,d):
    # A deterministic rotation also gives reserve articles regular exposure.
    if d.toordinal()%3:
        try:
            url='https://www.loc.gov/photos/?'+urllib.parse.urlencode({'q':'Youngstown Ohio','fo':'json','c':50})
            rows=[]
            for x in j(url).get('results',[]):
                title=x.get('title') or ''; link=x.get('id') or x.get('url'); desc=x.get('description') or []
                if isinstance(desc,str): desc=[desc]
                subjects=x.get('subject') or []
                if not isinstance(title,str) or not isinstance(link,str) or not link.startswith('https://www.loc.gov/'): continue
                if not re.search(r'youngstown|mahoning',str([title,desc,subjects]),re.I): continue
                rows.append((title,link,' '.join(str(v) for v in desc)[:1500],x.get('date') or ''))
            if rows:
                title,link,desc,date=rows[d.toordinal()%len(rows)]
                return f'<h3>{E(title)}</h3><p>{E(date)}</p><p>{E(desc)}</p><p><a href="{E(link)}">View archival record</a></p><p class="muted">Library of Congress</p>'
        except Exception as ex: print('valley LOC:',repr(ex))
        try:
            url='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode({'action':'query','generator':'search','gsrsearch':'Youngstown Ohio historical photograph','gsrnamespace':6,'gsrlimit':50,'format':'json'})
            rows=[x for x in j(url).get('query',{}).get('pages',{}).values() if re.search(r'youngstown|mahoning',x.get('title',''),re.I) and re.search(r'\b(18\d\d|19[0-7]\d|historic|postcard)\b',x.get('title',''),re.I)]
            if rows:
                x=rows[d.toordinal()%len(rows)]; title=x['title']; link='https://commons.wikimedia.org/wiki/'+urllib.parse.quote(title.replace(' ','_'))
                return f'<h3>{E(title.removeprefix("File:"))}</h3><p><a href="{E(link)}">View historical image and its original description</a></p><p class="muted">Wikimedia Commons</p>'
        except Exception as ex: print('valley Commons:',repr(ex))
    title,body,ref=_RESERVE[(d.toordinal()//3 if d.toordinal()%3==0 else d.toordinal())%len(_RESERVE)]
    return f'<h3>{E(title)}</h3><p>{E(body)}</p><p class="muted">Editorial reserve · <a href="https://en.wikipedia.org/wiki/{E(ref)}">Further reading</a></p>'
