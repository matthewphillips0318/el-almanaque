import random, html, json, datetime
E=html.escape
# Each unit includes an explanation and a model sentence with translation.
UNITS=[
('Present: -ar','Use the present for habits and current facts. Endings: o, as, a, amos, an.','Trabajo cada mañana.','I work every morning.','hablar trabajar estudiar caminar comprar'),
('Present: -er','Endings: o, es, e, emos, en.','Comemos en casa.','We eat at home.','comer beber aprender leer vender'),
('Present: -ir','Endings: o, es, e, imos, en.','Viven cerca.','They live nearby.','vivir abrir escribir recibir subir'),
('Preterite: -ar','Use the preterite for completed events. Endings: é, aste, ó, amos, aron.','Ayer trabajé.','Yesterday I worked.','hablar trabajar estudiar caminar comprar'),
('Preterite: -er and -ir','Endings: í, iste, ió, imos, ieron.','Ayer comimos juntos.','Yesterday we ate together.','comer beber aprender vivir abrir escribir recibir subir vender'),
('Imperfect: -ar','Use the imperfect for past habits or background. Endings: aba, abas, aba, ábamos, aban.','Antes caminaba mucho.','I used to walk a lot.','hablar trabajar estudiar caminar comprar'),
('Imperfect: -er and -ir','Endings: ía, ías, ía, íamos, ían.','De niño leía mucho.','As a child I read a lot.','comer beber aprender leer vivir abrir escribir recibir subir vender'),
('Future','Add é, ás, á, emos, án to the regular infinitive.','Mañana trabajaré.','Tomorrow I will work.','hablar trabajar estudiar caminar comprar comer beber vivir abrir escribir'),
('Conditional','Add ía, ías, ía, íamos, ían to the regular infinitive. Express what would happen.','Compraría un libro.','I would buy a book.','hablar trabajar estudiar caminar comprar comer beber vivir abrir escribir'),
('Present subjunctive: -ar','After expressions of desire such as espero que, regular -ar verbs use e, es, e, emos, en.','Espero que estudies.','I hope you study.','hablar trabajar estudiar caminar comprar'),
('Present subjunctive: -er and -ir','Regular -er and -ir verbs use a, as, a, amos, an after triggers such as espero que.','Espero que escribas.','I hope you write.','comer beber aprender vivir abrir escribir recibir subir vender'),
]
END=['o as a amos an','o es e emos en','o es e imos en','é aste ó amos aron','í iste ió imos ieron','aba abas aba ábamos aban','ía ías ía íamos ían','é ás á emos án','ía ías ía íamos ían','e es e emos en','a as a amos an']
MEAN=dict(zip('hablar trabajar estudiar caminar comprar comer beber aprender leer vender vivir abrir escribir recibir subir'.split(),'speak work study walk buy eat drink learn read sell live open write receive ascend'.split()))
WORDS='abeja abril acero actor agudo aldea altar amigo ancho antes apoyo arena aroma arroz astro autor avión ayuda baile bajar barco barro beber bello bolsa borde botas brazo breve brisa brote bueno burro cable cacao café calor campo canal canto carga carne carta causa cesta chico cielo cinta civil claro clase clave clima cobre coche color comer coral corte costa crema cuero culpa curso danza deber decir denso dicha dieta disco doble dulce echar enero entrar error etapa exacto falda falso falta favor fecha feliz feria fibra ficha final firma flaco flor fruto fuego funda gasto gente gesto globo golpe gorra gozar grado grano grave grupo gusto hablar hacer hasta hielo hierro hogar honor hotel hueso huida humor ideal igual isla jabón jamás joven jugar julio junio justo labor largo leche legal lento letra libre libro lindo línea lista listo llave lluvia local lograr lucha luego lugar lunes luz madre magia mango manso marca marco marea marzo matar mayor media medio mejor menor mente mesa metal metro miedo mirar mismo mitad móvil monte moral motor mundo museo mutuo nacer nadar naval negro necio nevada nieto nieve noble noche norma norte novia nube nuevo nunca oasis obrar oeste olivo orden oreja oruga padre pagar palma papel parar pared parte paseo pasta patio pausa pecho pedir pegar pelea peral perro pesca piano pieza pilar pinta pista placa playa plaza pleno plomo pobre poder poema poeta polar polvo poner postal prado presa prima primo punto queso rabia radio rama rango rasgo ratón razón recto regla reino reloj renta resta ritmo rival roble rocas ronda rostro rubio ruido rural saber sacar salir salsa salto salud santo sauce secar selva senda señor serie servir silla signo silbo sitio sobre socio solar sonda soñar suave subir sudor suelo sueño surco tabla talle tango tanto tarde tarea taza techo tela tema tener tenor tenue terco texto tibio tigre tinta tocar tomar tonto torre total traje tramo trato trigo trono trozo tumba turno unión único untar urbano usar útil valor vapor varón vasto vecino verde verso vestir viaje vidrio viejo vigor villa vino virus vista vital vivir vuelo yegua yerno yogur zorro zurdo'.split()
import unicodedata
def norm(w):return ''.join(c for c in unicodedata.normalize('NFD',w.upper()) if c not in '\u0301\u0308') if 'ñ' not in w.lower() else w.upper().replace('Á','A').replace('É','E').replace('Í','I').replace('Ó','O').replace('Ú','U')
WORDS=sorted({norm(w) for w in WORDS if len(w)==5})
def lesson(d):
 n=max(0,(d-datetime.date(2026,12,9)).days); unit=(n//7)%len(UNITS); title,ex,model,tr,verbs=UNITS[unit]; rng=random.Random(n); verbs=verbs.split(); pron=['yo','tú','ella','nosotros','ellos']; out=f'<div class="kicker">Course · Week {n//7+1} · Unit {unit+1} of {len(UNITS)}</div><h3>{E(title)}</h3><p>{E(ex)}</p><p lang="es">{E(model)}</p><details><summary>Translation</summary>{E(tr)}</details><h3>Vocabulario</h3>'+''.join(f'<p>{v} · {MEAN[v]}</p>' for v in verbs)+ '<h3>Práctica</h3>'
 for v,p in rng.sample([(v,p) for v in verbs for p in range(5)],10):
  a=(v if unit in (7,8) else v[:-2])+END[unit].split()[p]; out+=f'<p>{"Espero que " if unit>=9 else ""}{pron[p]} ___ ({v})</p><details><summary>Respuesta</summary>{a}</details>'
 return out+'<p class="muted">Original instructional material · regular verb practice</p>'
def count(g):
 best=None; opts=None
 for i,v in enumerate(g):
  if not v:
   r,c=divmod(i,9); used=set(g[r*9:r*9+9]+g[c::9]+[g[y*9+x] for y in range(r//3*3,r//3*3+3) for x in range(c//3*3,c//3*3+3)]); o=set(range(1,10))-used
   if not o:return 0
   if opts is None or len(o)<len(opts):best,opts=i,o
 if best is None:return 1
 total=0
 for v in opts:
  g[best]=v; total+=count(g);g[best]=0
  if total>=2:break
 return total
def sudoku(rng):
 def order():return [3*b+i for b in rng.sample(range(3),3) for i in rng.sample(range(3),3)]
 nums=rng.sample(range(1,10),9); sol=[nums[(r*3+r//3+c)%9] for r in order() for c in order()] # column order must be shared across rows
 rows,cols=order(),order();sol=[nums[(r*3+r//3+c)%9] for r in rows for c in cols];g=sol[:]
 for i in rng.sample(range(81),81):
  old=g[i];g[i]=0
  if count(g)!=1:g[i]=old
  if g.count(0)>=42:break
 return g,sol
def games(d):
 rng=random.Random(d.toordinal());g,sol=sudoku(rng); target=WORDS[d.toordinal()%len(WORDS)]; key=str(d)
 return f'''<h3>La palabra secreta</h3><p>Guess a five-letter Spanish word. Accents are omitted; Ñ is retained.</p><div id="wg"></div><input id="wi" maxlength="5" aria-label="Spanish word"><button id="wb">Probar</button><p id="wm" aria-live="polite"></p><h3>Sudoku</h3><div id="sg" style="display:grid;grid-template-columns:repeat(9,1fr);max-width:360px"></div><button id="sb">Comprobar</button><p id="sm" aria-live="polite"></p><script>(()=>{{const target={json.dumps(target)},words={json.dumps(WORDS)},g={g},sol={sol},key={json.dumps(key)};const el=id=>document.getElementById(id);let guesses=[];try{{guesses=JSON.parse(localStorage.getItem('word-'+key)||'[]')}}catch(e){{}}function save(k,v){{try{{localStorage.setItem(k,JSON.stringify(v))}}catch(e){{}}}}function draw(){{el('wg').replaceChildren();for(const w of guesses){{let row=document.createElement('div'),a=Array(5).fill(0),r=target.split('');for(let i=0;i<5;i++)if(w[i]===target[i]){{a[i]=2;r[i]=null}}for(let i=0;i<5;i++)if(!a[i]&&r.includes(w[i])){{a[i]=1;r[r.indexOf(w[i])]=null}}for(let i=0;i<5;i++){{let t=document.createElement('span');t.textContent=w[i];t.style.cssText='display:inline-block;text-align:center;width:30px;margin:2px;color:white;background:'+['#777','#a18a45','#507354'][a[i]];row.append(t)}}el('wg').append(row)}}let done=guesses.includes(target)||guesses.length>=6;el('wb').disabled=done;el('wm').textContent=done?'Palabra: '+target:''}}el('wb').onclick=()=>{{let w=el('wi').value.toUpperCase().replace(/[ÁÉÍÓÚÜ]/g,c=>'AEIOUU'['ÁÉÍÓÚÜ'.indexOf(c)]);if(!words.includes(w)){{el('wm').textContent='Word not in the puzzle dictionary.';return}}guesses.push(w);save('word-'+key,guesses);el('wi').value='';draw()}};draw();let saved=[];try{{saved=JSON.parse(localStorage.getItem('sudoku-'+key)||'[]')}}catch(e){{}}let cells=g.map((v,i)=>{{let t=document.createElement('input');t.maxLength=1;t.inputMode='numeric';t.setAttribute('aria-label','Row '+(Math.floor(i/9)+1)+' column '+(i%9+1));t.value=v||saved[i]||'';t.readOnly=!!v;t.style.cssText='width:100%;min-width:0;aspect-ratio:1;text-align:center;padding:0;border:1px solid #aaa;background:'+(v?'#ded8c8':'transparent')+';border-right-width:'+(i%3===2?2:1)+'px;border-bottom-width:'+(Math.floor(i/9)%3===2?2:1)+'px';el('sg').append(t);return t}});cells.forEach(t=>t.oninput=()=>{{t.value=t.value.replace(/[^1-9]/g,'');save('sudoku-'+key,cells.map(t=>t.value))}});el('sb').onclick=()=>el('sm').textContent=cells.every((t,i)=>Number(t.value)===sol[i])?'¡Correcto!':'Not solved yet.'}})();</script>'''
