let vendor='',operation='',selected=2,rule='',rows=[];
const decisions=new Map(),ledger=new Set();
const fields=['operation','article','fournisseur','sku','ean','colisage','prix_colis_eur','prix_unitaire_eur','date_effet','date_fin','cle_delta'];
const eur=(x,d=2)=>x==null?'N/D':fmt(Number(x),d)+' €';
const variation=x=>x==null?'N/D':(x>0?'+':'')+fmt(x,1)+' %';
const status=r=>decisions.get(r.ligne)||r.etat;
const color=r=>status(r)==='Admis'?'ok':status(r)==='À valider'?'':'warn';
const changes=()=>rows.filter(r=>status(r)==='Admis'&&r.operation!=='Inchangé'&&!ledger.has(r.cle_delta));
function inspect(n){selected=n;show(1)}
function decide(n,value){
  const row=data.rows.find(r=>r.ligne===n);
  if(row.etat!=='À valider'||ledger.has(row.cle_delta))return;
  if(value)decisions.set(n,value);else decisions.delete(n);
  draw();
}
function exportChanges(){
  const next=changes();
  if(!next.length)return;
  download('import-tarifs',next.map(r=>Object.fromEntries(fields.map(k=>[k,r[k]]))));
  next.forEach(r=>ledger.add(r.cle_delta));
  draw();
}
function choices(x){
  if(ledger.has(x.cle_delta))return pill('Déjà exporté','ok');
  if(x.etat!=='À valider')return pill(x.etat,color(x));
  return `<div class="row"><button class="primary" onclick="decide(${x.ligne},'Admis')">Accepter</button><button onclick="decide(${x.ligne},'Refusé')">Refuser</button>${decisions.has(x.ligne)?`<button onclick="decide(${x.ligne},'')">Annuler</button>`:''}</div>`;
}
function draw(){
  rows=data.rows.filter(r=>(!vendor||r.fournisseur===vendor)&&(!operation||r.operation===operation));
  if(!rows.some(r=>r.ligne===selected))selected=rows[0]?.ligne;
  const accepted=rows.filter(r=>status(r)==='Admis'),blocked=rows.filter(r=>r.etat==='Bloqué');
  const pending=rows.filter(r=>status(r)==='À valider');
  const delta=changes(),n=rows.length;
  $('stamp').innerHTML='Tarif du 1ᵉʳ octobre 2026';
  $('filters').innerHTML=select('Fournisseur','vendor',[['','Tous les fournisseurs'],...uniq(data.rows,'fournisseur')],vendor,'vendor=this.value;draw()')+
    select('Opération envisagée','operation',[['','Toutes'],...uniq(data.rows,'operation')],operation,'operation=this.value;draw()')+
    '<button onclick="vendor=operation=\'\';inspect(2)">Comparer les colis</button><button onclick="location.reload()">Réinitialiser</button>';
  tabs(['Bilan du lot','Avant et après','Validation et export']);
  const kpis=`<div class="kpis">${kpi('Lignes admises',pct(accepted.length,n),accepted.length+' admises sur '+n+' reçues')}${kpi('Blocages',blocked.length,'Correction à la source')}${kpi('À valider',pending.length,'Variation absolue > '+data.seuil+' %')}${kpi('Complétude',pct(sum(rows,'remplis'),n*data.champs),'Champs obligatoires remplis')}</div>`;
  let html='';
  if(page===0){
    const ops=['Modification','Création','Inchangé'].map(op=>({op,n:accepted.filter(r=>r.operation===op).length}));
    html=kpis+'<div class="pair">'+card('Lignes admises par opération',`<p>${ops[0].n} prix ou conditionnements modifiés et ${ops[1].n} nouveaux articles.</p><div class="bars">${ops.map(x=>bar(x.op,x.n/accepted.length,x.n)).join('')}</div><small>Les tarifs inchangés ne génèrent aucun import.</small>`,pill(delta.length+' à exporter'))+
      card('Décisions en attente',`<p>Vérifier le prix par unité avant toute validation. Le fournisseur et le SKU identifient un article.</p><div class="line"></div>${pending.length?`<h3>${pending[0].article} · ${variation(pending[0].variation)} à l’unité</h3><p>${eur(pending[0].ancien_prix)} les ${pending[0].ancien_colisage} unités → ${eur(pending[0].prix_colis_eur)} les ${pending[0].colisage} unités.</p><button class="plain" onclick="inspect(${pending[0].ligne})">Examiner cet écart →</button>`:'<p>Aucun arbitrage sur cette sélection.</p>'}`)+'</div>'+
      card('Détail des articles',table(['Ligne','Article','Fournisseur','SKU','Ancien unitaire','Nouvel unitaire','Écart','Décision','Fiche'],rows.map(x=>[x.ligne,x.article,x.fournisseur,x.sku,eur(x.ancien_unitaire,4),eur(x.prix_unitaire_eur,4),variation(x.variation),pill(status(x),color(x)),`<button onclick="inspect(${x.ligne})">Voir</button>`])),pill(n+' lignes'));
  }else if(page===1){
    const r=rows.find(x=>x.ligne===selected);
    html=!r?'<div class="banner">Aucune ligne pour cette sélection.</div>':
      card(r.article+' · '+r.fournisseur+' · SKU '+r.sku,`<p>Du ${date(r.date_effet)} au ${date(r.date_fin)} · EAN ${r.ean}</p>${table(['Indicateur','Catalogue','Nouveau tarif'],[['Prix du colis',eur(r.ancien_prix),eur(r.prix_colis_eur)],['Unités par colis',r.ancien_colisage??'—',r.colisage??'—'],['Prix par unité',eur(r.ancien_unitaire,4),eur(r.prix_unitaire_eur,4)]])}`,select('Ligne du classeur','ligne',rows.map(x=>[x.ligne,x.ligne+' · '+x.article]),selected,'selected=Number(this.value);draw()'))+
      '<div class="pair">'+card('Variation du prix unitaire',`<div class="num">${variation(r.variation)}</div><p>${r.prix_unitaire_eur?'Le prix du colis est divisé par le nombre d’unités.':'Aucun tarif unitaire comparable. Contrôler le prix, le colisage, la devise et l’unité.'}</p>`)+
      card('Décision',`<p>${r.motif}</p><div class="line"></div>${choices(r)}<p><button class="plain" onclick="show(2)">Voir le fichier à exporter →</button></p>`,pill(status(r),color(r)))+'</div>';
  }else{
    const cases=rows.filter(x=>x.etat!=='Admis'&&(!rule||status(x)===rule));
    html=card('Import proposé · '+delta.length,`<p>${delta.filter(x=>x.operation==='Création').length} créations et ${delta.filter(x=>x.operation==='Modification').length} modifications. ${ledger.size} lignes déjà exportées dans cette session, tous filtres confondus.</p><small>Le téléchargement marque les clés comme exportées. Une réinitialisation efface le journal temporaire.</small>`,
      `<button class="primary" onclick="exportChanges()" ${delta.length?'':'disabled'}>Télécharger le CSV</button>`)+
      card('Dossiers soumis à contrôle',table(['Ligne','Article','Motif','Écart','État','Action'],cases.map(x=>[x.ligne,`<button onclick="inspect(${x.ligne})">${x.article}</button>`,x.motif,variation(x.variation),pill(status(x),color(x)),choices(x)])),select('État','regle',[['','Tous'],'Bloqué','À valider','Refusé','Admis'],rule,'rule=this.value;draw()'))+
      card('Aperçu du fichier accepté',table(['Action','Article','SKU','EAN','Prix / unité','Date d’effet'],delta.map(x=>[x.operation,x.article,x.sku,x.ean,eur(x.prix_unitaire_eur,4),date(x.date_effet)])));
  }
  $('view').innerHTML=html;
}
draw();
