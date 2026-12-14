"""Contrôle d'un tarif fournisseur, décisions, puis simulation de rejeu."""
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from hashlib import sha256
from random import Random
from io import BytesIO
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from io_local import DATA, OUT, read, write, dump

FIELDS=['fournisseur','sku','ean','colisage','prix_colis','devise','date_effet','date_fin','unite']
EXPORT=['operation','article','fournisseur','sku','ean','colisage','prix_colis_eur','prix_unitaire_eur',
        'date_effet','date_fin','cle_delta']
Q=Decimal('0.0001')


def money(x):
    return Decimal(str(x).strip().replace(' ','').replace(',','.'))


def unit(total,pack):
    if pack<=0: raise ValueError('Conditionnement non positif')
    return (money(total)/pack).quantize(Q,rounding=ROUND_HALF_UP)


def ean13(prefix):
    total=sum(int(v)*(1 if i%2==0 else 3) for i,v in enumerate(prefix))
    return prefix+str((-total)%10)


def workbook(rows):
    wb=Workbook()
    ws=wb.active
    ws.title='Tarif'
    ws.append(FIELDS)
    for x in rows: ws.append([x[k] for k in FIELDS])
    ws.freeze_panes='C2'
    ws.auto_filter.ref=ws.dimensions
    for i,c in enumerate(ws[1]):
        c.fill=PatternFill('solid',fgColor='183D51')
        c.font=Font(color='FFFFFF',bold=True)
        ws.column_dimensions[get_column_letter(i+1)].width=20
    # Figer les dates du conteneur et du document pour un rejeu identique.
    wb.properties.created=datetime(2026,8,1)
    stream=BytesIO()
    wb.save(stream)
    with ZipFile(stream) as src, ZipFile(DATA/'tarif_fournisseur.xlsx','w') as dst:
        for name in src.namelist():
            content=src.read(name)
            if name=='docProps/core.xml':
                import re
                content=re.sub(b'(?<=modified xsi:type="dcterms:W3CDTF">)[^<]+',b'2026-08-01T00:00:00Z',content)
                content=re.sub(b'(<dcterms:modified[^>]*>)[^<]+',rb'\g<1>2026-08-01T00:00:00Z',content)
            dst.writestr(ZipInfo(name,(2026,8,1,0,0,0)),content,compress_type=ZIP_DEFLATED)


def generate():
    rng=Random(42)
    existing,links,rows=[],[],[]
    for i in range(1,121):
        provider='F-A' if i<=60 else 'F-B'
        sku=f'{(i-1)%60+1:06}'
        code=f'ART-{i:04}'
        ean=ean13(f'200{i:09}')
        pack=rng.choice([6,12,24])
        old=rng.randint(120,3900)/100
        delta=rng.choice([0,0,0,-.05,.05,.08,.28])
        new=round(old*(1+delta),2)
        newpack=pack
        if i==1: old,pack,new,newpack=18,12,24,24
        if i<=105:
            links.append(dict(fournisseur=provider,sku=sku,article=code))
            existing.append(dict(article=code,fournisseur=provider,unite='U',prix=f'{old:.2f}',
                                 colisage=pack,devise='EUR',actif=1,ean=ean))
        rows.append(dict(fournisseur=provider,sku=' '+sku+' ',ean=ean,colisage=newpack,
                         prix_colis=f'{new:.2f}'.replace('.',','),devise='EUR',
                         date_effet='2026-10-01',date_fin='2026-12-31',unite='U'))
    rows[1]['colisage']=0
    rows[2]['ean']=rows[3]['ean']
    rows[4]['devise']='USD'
    rows[5]['prix_colis']=None
    rows[6]['unite']='KG'
    rows[7]['ean']='2000000000007'
    rows[8]['date_fin']='2026-09-10'
    rows.append({**rows[9],'date_effet':'2026-11-01','prix_colis':'18,00'})
    write('catalogue_erp',existing)
    write('correspondances',links)
    write('regles',[dict(devise='EUR',seuil_pct='20',unite='U')])
    workbook(rows)


def import_file(folder):
    wb=load_workbook(folder/'tarif_fournisseur.xlsx',read_only=True,data_only=True)
    records=wb['Tarif'].values
    if list(next(records))!=FIELDS: raise ValueError('Schéma du tarif incompatible')
    rows=[dict(zip(FIELDS,['' if v is None else str(v).strip().upper() for v in x])) for x in records]
    wb.close()
    return rows


def key(r):
    return r['fournisseur'],r['sku']


def build(folder=DATA):
    source=import_file(folder)
    erp={r['article']:r for r in read('catalogue_erp',folder)}
    mapping=read('correspondances',folder)
    links={key(r):r['article'] for r in mapping}
    if len(links)!=len(mapping): raise ValueError('Clé fournisseur et SKU ambiguë')
    rule=read('regles',folder)[0]
    by_ean=defaultdict(set)
    periods=defaultdict(list)
    for i,r in enumerate(source):
        by_ean[r['ean']].add(key(r))
        try:
            a,b=(date.fromisoformat(r[k]) for k in ('date_effet','date_fin'))
        except ValueError: continue
        if a<=b: periods[key(r)].append((i,a,b))
    collisions=set()
    for intervals in periods.values():
        for i,a,b in intervals:
            if any(j!=i and a<=end and start<=b for j,start,end in intervals): collisions.add(i)
    results=[]
    for i,r in enumerate(source):
        problems=[]
        if not all(r.values()): problems.append('Champ absent')
        code=links.get(key(r))
        old=erp.get(code)
        if code and (not old or old['fournisseur']!=r['fournisseur'] or old['actif']!='1'):
            problems.append('Lien ERP invalide')
        if r['devise']!=rule['devise'] or (old and old['devise']!=r['devise']): problems.append('Devise incompatible')
        if r['unite']!=rule['unite'] or (old and old['unite']!=r['unite']): problems.append('Unité incompatible')
        ean=r['ean']
        if len(ean)!=13 or not ean.isascii() or not ean.isdigit() or ean13(ean[:12])!=ean:
            problems.append('EAN invalide')
        if len(by_ean[ean])>1: problems.append('EAN partagé')
        if old and old['ean']!=ean: problems.append('Écart EAN')
        if i in collisions: problems.append('Chevauchement')
        if not any(j==i for j,_,_ in periods[key(r)]): problems.append('Période invalide')
        pack,total=None,None
        try:
            pack=int(r['colisage'])
            if pack<=0: raise ValueError
        except ValueError:
            problems.append('Colisage invalide')
        try:
            total=money(r['prix_colis'])
            if not total.is_finite() or total<=0 or total.as_tuple().exponent < -2:
                raise InvalidOperation
        except InvalidOperation:
            total=None
            problems.append('Prix invalide')
        new_unit=unit(total,pack) if total and pack and pack>0 and r['devise']=='EUR' and r['unite']=='U' else None
        old_unit=unit(old['prix'],int(old['colisage'])) if old else None
        variation=100*(new_unit-old_unit)/old_unit if old_unit and new_unit is not None else None
        operation='Création' if old is None else 'Modification'
        if old and pack==int(old['colisage']) and total==money(old['prix']) and not problems:
            operation='Inchangé'
        state='Bloqué' if problems else 'À valider' if variation is not None and abs(variation)>money(rule['seuil_pct']) else 'Admis'
        digest=sha256('|'.join([*key(r),r['ean'],str(pack),str(total),r['date_effet'],r['date_fin']]).encode()).hexdigest()[:20]
        results.append(dict(ligne=i+2,article=code or 'N-'+r['fournisseur']+'-'+r['sku'],
            fournisseur=r['fournisseur'],sku=r['sku'],ean=ean,date_effet=r['date_effet'],date_fin=r['date_fin'],
            ancien_colisage=int(old['colisage']) if old else None,ancien_prix=old['prix'] if old else None,
            ancien_unitaire=str(old_unit) if old else None,colisage=pack,prix_colis_eur=str(total) if total and r['devise']=='EUR' else None,
            prix_unitaire_eur=str(new_unit) if new_unit is not None else None,operation=operation,etat=state,
            variation=float(variation) if variation is not None else None,motif=' · '.join(problems) or ('Écart supérieur au seuil' if state=='À valider' else 'Conforme'),
            cle_delta=digest,remplis=sum(bool(v) for v in r.values())))
    return dict(rows=results,seuil=rule['seuil_pct'],champs=len(FIELDS))


def delta(model,approvals=(),ledger=()):
    done=set(ledger)
    accepted=[]
    for r in model['rows']:
        if r['etat']=='Bloqué' or (r['etat']=='À valider' and r['ligne'] not in approvals): continue
        if r['operation']=='Inchangé' or r['cle_delta'] in done: continue
        accepted.append({k:r[k] for k in EXPORT})
        done.add(r['cle_delta'])
    return accepted,sorted(done)


def export(model):
    rows=model['rows']
    write('controle',rows,OUT)
    write('a_revoir',[r for r in rows if r['etat']!='Admis'],OUT)
    accepted,ledger=delta(model)
    for kind,name in [('Création','creations'),('Modification','modifications')]:
        write(name,[r for r in accepted if r['operation']==kind],OUT,EXPORT)
    write('journal_simule',[dict(cle_delta=k) for k in ledger],OUT)
    replay,_=delta(model,ledger=[r['cle_delta'] for r in read('journal_simule',OUT)])
    write('rejeu',replay,OUT,EXPORT)
    dump('bilan',dict(entrees=len(rows),statuts=dict(Counter(r['etat'] for r in rows)),
                      operations=dict(Counter(r['operation'] for r in accepted)),rejeu=len(replay)))
