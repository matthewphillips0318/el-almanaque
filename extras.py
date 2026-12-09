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
def valley(j,d):
    url='https://www.loc.gov/pictures/?'+urllib.parse.urlencode({'q':'Youngstown Ohio','fo':'json','sp':1+d.toordinal()%5})
    data=j(url); rows=[]
    for x in data.get('results',[]):
        title=x.get('title',''); link=x.get('url') or x.get('id'); image=x.get('image') or {}; img=image.get('full') or image.get('thumb') if isinstance(image,dict) else None
        if title and isinstance(link,str) and link.startswith('https://') and re.search('youngstown|mahoning',title,re.I): rows.append((title,link,img,x.get('created_published','')))
    if not rows: raise ValueError('No local archive records')
    title,link,img,date=rows[d.toordinal()%len(rows)]
    # Link to record rather than republish images with uncertain rights.
    return f'<h3>{E(title)}</h3><p>{E(date)}</p><p><a href="{E(link)}">View historical photograph or document</a></p><p class="muted">Library of Congress · Prints and Photographs</p>'
def history(j,d):
    data=j(f'https://en.wikipedia.org/api/rest_v1/feed/onthisday/events/{d.month:02}/{d.day:02}')['events']; chosen=[]
    for lo,hi in [(-9999,499),(500,1499),(1500,1799),(1800,1899),(1900,1949),(1950,2100)]:
        rows=[x for x in data if lo<=x['year']<=hi]; preferred=[x for x in rows if not re.search(r'killed|massacre|crash|bombing|shooting|disaster|attack',x['text'],re.I)]; rows=preferred or rows
        if rows: chosen.append(rows[d.toordinal()%len(rows)])
    return ''.join(f'<h3>{E(x["year"])}</h3><p>{E(x["text"])}</p>' for x in chosen)+'<p><a href="https://en.wikipedia.org/wiki/'+d.strftime('%B_')+str(d.day)+'">Wikipedia contributors</a> · CC BY-SA</p>'
