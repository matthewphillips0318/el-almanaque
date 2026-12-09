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
    # Museum search uses a JSON query, with an independent Met fallback.
    import json
    try:
        params={'query':json.dumps({'term':{'is_public_domain':True}}),'fields':'id,title,artist_display,date_display,image_id,is_public_domain','limit':50,'page':1+d.toordinal()%10}
        data=j('https://api.artic.edu/api/v1/artworks/search?'+urllib.parse.urlencode(params))
        rows=[x for x in data['data'] if x.get('is_public_domain') and x.get('image_id')]; x=rows[d.toordinal()%len(rows)]
        img='https://www.artic.edu/iiif/2/'+x['image_id']+'/full/843,/0/default.jpg'
        return picture(x['title'],img,(x.get('artist_display') or '')+' · '+(x.get('date_display') or ''),'https://www.artic.edu/artworks/'+str(x['id']),'Art Institute of Chicago · public domain')
    except Exception as ex:
        print('Chicago art',repr(ex))
    ids=[436535,437133,436532,437127,436524,436105,435882]
    for i in range(len(ids)):
        try:
            x=j('https://collectionapi.metmuseum.org/public/collection/v1/objects/'+str(ids[(d.toordinal()+i)%len(ids)]))
            if x.get('isPublicDomain') and x.get('primaryImageSmall'):
                return picture(x['title'],x['primaryImageSmall'],(x.get('artistDisplayName') or '')+' · '+(x.get('objectDate') or ''),x['objectURL'],'Metropolitan Museum of Art · public domain')
        except Exception as ex: print('Met art',repr(ex))
    raise ValueError('No usable museum artwork')
def picture(title,img,body,url,credit):
    return f'<h3>{E(title)}</h3><img loading="lazy" src="{E(img)}" alt="{E(title)}" style="width:100%;height:auto"><p>{E(body)}</p>'+link(url,credit)
def nature(j,d):
    terms=['Earth forest','Earth snow','Earth lakes','Earth clouds','Earth ocean']
    data=j('https://images-api.nasa.gov/search?'+urllib.parse.urlencode({'q':terms[d.toordinal()%5],'media_type':'image'}))
    rows=[]
    for item in data['collection']['items']:
        a=(item.get('data') or [{}])[0]; desc=a.get('description') or ''; imgs=[x['href'] for x in item.get('links',[]) if x.get('rel')=='preview' and x.get('href')]
        if len(desc)>180 and imgs and a.get('nasa_id') and not re.search(r'launch|press conference|briefing',a.get('title',''),re.I): rows.append((a,desc,imgs[0]))
    a,desc,img=rows[d.toordinal()%len(rows)]
    return picture(a['title'],img,desc,'https://images.nasa.gov/details/'+urllib.parse.quote(a['nasa_id'],safe=''),'NASA Image and Video Library · original caption')
