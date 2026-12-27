from pathlib import Path
import re,json,csv
root=Path(__file__).parent
d=root/'docs'
links=['index','acceso','clima','veranos','espacial','inundacion']
labels=['Inicio','Accesibilidad','Calor y vegetación','2015–2025','Patrones térmicos','Inundabilidad']
repo='https://github.com/ronaldalvarez777-jpg/geovinalopo'
def header(page):
    items=''.join(f'<a href="{key}.html"'+(' aria-current="page"' if key==page else '')+f'>{label}</a>' for key,label in zip(links,labels))
    return f'''<header class="gv"><a class="brand" href="./"><svg style="width:29px;height:29px" viewBox="0 0 32 32" fill="none" stroke="#88efbc" stroke-width="2.5"><path d="M2 10L16 3 30 10 16 17Z M2 16L16 23 30 16 M2 22L16 29 30 22"/></svg>GeoVinalopó</a><div class="gvlinks" role="navigation" aria-label="Secciones">{items}</div><a class="git" href="{repo}">GitHub ↗</a></header>'''
for key,template in zip(links[1:],['visor.html.in','clima.in','veranos.in','espacial.in','inundacion.in']):
    for path in [root/template,d/(key+'.html')]:
        s=re.sub('<header.*?</header>',header(key),path.read_text(),count=1)
        if 'geo.css' not in s:s=s.replace('</style>','</style><link rel="stylesheet" href="geo.css">',1)
        path.write_text(s)
method=d/'metodo.html'
method.write_text(re.sub('<header.*?</header>',header('metodo'),method.read_text(),count=1))
areas,roads,points=json.loads((d/'acceso.html').read_text().split('const [areas,roads,points]=')[1].split(';')[0])
art=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2000 -1700 4000 3400" role="img" aria-label="Calles de Novelda y destinos del estudio de accesibilidad"><defs><clipPath id="cut"><circle r="1500"/></clipPath></defs><path d="{roads}" fill="none" stroke="#33595b" stroke-width="6"/><circle r="1500" fill="#134d50" stroke="#9cdabe" stroke-width="5"/><g clip-path="url(#cut)"><path d="{roads}" fill="none" stroke="#91dac1" stroke-width="7"/>'''
for _,_,pos in points:
 x,y=pos.split(',')
 art+=f'<circle cx="{x}" cy="{y}" r="24" fill="#ffb772" stroke="#12393d" stroke-width="6"/>'
art+='</g></svg>'
(d/'novelda.svg').write_text(art)
cards=''
for key,title,metric,detail in [
 ('acceso','Novelda en 15 minutos','51,4 %','de residentes del área piloto con acceso estimado a cinco tipos de servicio a pie.'),
 ('clima','Calor y vegetación','47,58 °C','de temperatura superficial mediana en el verano de 2025. Explora su relación con el NDVI.'),
 ('veranos','Once veranos en Novelda','+3,43 °C','de diferencia entre las medianas de superficie de 2015 y 2025 según Landsat 8.'),
 ('espacial','Patrones térmicos','11 celdas','formaron parte de agrupaciones cálidas en al menos ocho de los once veranos.'),
 ('inundacion','Relieve e inundabilidad','6 franjas','de validación espacial para contrastar un bosque aleatorio con PATRICOVA.')]:
 if key=='inundacion':
    pic=''
    for i,row in enumerate(list(csv.DictReader(open(d/'validacion.csv')))[:6]):
        for j,k in enumerate(['AP_pendiente','AP_modelo']):
            h=float(row[k])*150
            color=['#b26c35','#007a71'][j]
            pic+=f'<rect x="{12+37*i+14*j}" y="{100-h}" height="{h}" width="12" fill="{color}"/>'
 elif key=='acceso':
    pic='<g transform="translate(120 53) scale(.033)">'+''.join(f'<path d="{p}" fill="{("#efb27b" if not n or a[11]/n<.5 else "#18847d")}" stroke="white" stroke-width="18"/>' for _,p,n,a in areas)+'</g>'
 elif key=='veranos':
    pts=[(12+i*21.6,94-(float(r['mediana_C'])-43)*17) for i,r in enumerate(csv.DictReader(open(d/'veranos.csv')))]
    pic='<path stroke="#bcd1ca" d="M12 25H228M12 60H228M12 95H228"/><polyline fill="none" stroke="#087469" stroke-width="3" points="'+' '.join(f'{x},{y}' for x,y in pts)+'"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#0b7769"/>' for x,y in pts)
 else:
    pic=''
    for r in csv.DictReader(open(d/'cuadricula.csv')):
        if r['verano']!='2025':continue
        color=['#326ba2','#b9cecc','#d34e30'][int(r['grupo'])+1] if key=='espacial' else ['#32859a','#85bdbe','#fee0a1','#f39955','#cf4f31','#942039'][min(5,max(0,int(float(r['lst_C'])-45)))]
        size=4.5 if key=='espacial' else 5.1
        pic+=f'<rect x="{70+5*int(r["columna"])}" y="{4+5*int(r["fila"])}" width="{size}" height="{size}" fill="{color}"/>'
 cards+=f'<a class="card" href="{key}.html"><svg aria-hidden="true" viewBox="0 0 240 108">{pic}</svg><div><h3>{title}</h3><b>{metric}</b><p>{detail}</p></div><em>Abrir análisis →</em></a>'
(d/'index.html').write_text((root/'inicio.in').read_text().replace('CABECERA',header('index')).replace('TARJETAS',cards))
