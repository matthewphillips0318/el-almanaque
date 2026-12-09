import re, html, urllib.parse
E=lambda x:html.escape(str(x),quote=True)
def link(url,label):return f'<p class="muted"><a href="{E(url)}">{E(label)}</a></p>'
def book(fetch,d,books):
    author,title,num,lang=books[d.toordinal()%len(books)]
    raw=fetch(f'https://www.gutenberg.org/cache/epub/{num}/pg{num}.txt').decode('utf-8-sig')
    parts=re.split(r'\*\*\* (?:START|END) OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*',raw,flags=re.I)
    if len(parts)<3:raise ValueError('Missing book boundaries')
    rows=[' '.join(p.split()) for p in re.split(r'\n\s*\n',parts[1])]; rows=[p for p in rows if 250<=len(p)<=1600 and not re.search('Gutenberg|copyright|license',p,re.I)]
    return f'<h3>{E(title)}</h3><p class="drop" lang="{lang}">{E(rows[(d.toordinal()//len(books))%len(rows)])}</p>'+link(f'https://www.gutenberg.org/ebooks/{num}',author+' · Project Gutenberg · excerpt')
def art(j,d):
    params={'query[term][is_public_domain]':'true','fields':'id,title,artist_display,date_display,image_id,is_public_domain','limit':20,'page':1+d.toordinal()%100}
    data=j('https://api.artic.edu/api/v1/artworks/search?'+urllib.parse.urlencode(params)); rows=[x for x in data['data'] if x.get('is_public_domain') and x.get('image_id')]; x=rows[d.toordinal()%len(rows)]; img=data['config']['iiif_url']+'/'+x['image_id']+'/full/843,/0/default.jpg'
    return f'<h3>{E(x["title"])}</h3><img loading="lazy" src="{E(img)}" alt="{E(x["title"])}" style="width:100%;height:auto"><p>{E(x.get("artist_display") or "")} · {E(x.get("date_display") or "")}</p>'+link('https://www.artic.edu/artworks/'+str(x['id']),'Art Institute of Chicago · public domain')
def nature(j,d):
    data=j('https://images-api.nasa.gov/search?'+urllib.parse.urlencode({'q':['Earth forest','Earth snow','Earth lakes','Earth clouds','Earth ocean'][d.toordinal()%5],'media_type':'image'})); rows=data['collection']['items']; a=rows[d.toordinal()%len(rows)]['data'][0]; return f'<h3>{E(a["title"])}</h3>'+link('https://images.nasa.gov/details/'+urllib.parse.quote(a['nasa_id'],safe=''),'NASA Image and Video Library · scientific context and imagery')
