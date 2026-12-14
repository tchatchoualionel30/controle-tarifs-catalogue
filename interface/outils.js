let page=0;
const $=id=>document.getElementById(id);
const fmt=(x,d=0)=>x==null?'N/D':x.toLocaleString('fr-FR',{minimumFractionDigits:d,maximumFractionDigits:d});
const pct=(x,y)=>y?fmt(100*x/y,1)+' %':'N/D';
const sum=(items,key)=>items.reduce((s,r)=>s+Number(r[key]),0);
const uniq=(items,key)=>[...new Set(items.map(r=>r[key]))].sort();
const esc=value=>String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const date=s=>s?s.split('-').reverse().join('/'):'—';
const pill=(v,cls='')=>`<span class="pill ${cls}">${esc(v)}</span>`;
const kpi=(title,val,sub)=>`<div class="kpi"><h3>${title}</h3><div class="num">${val}</div><small>${sub}</small></div>`;
const card=(title,body,aside='')=>`<section class="card"><div class="row"><h2>${title}</h2>${aside}</div>${body}</section>`;
const bar=(label,ratio,val,hot=false)=>`<div class="bar">${label}<span class="track"><i class="${hot?'hot':''}" style="width:${Math.min(100,Math.max(0,ratio*100||0))}%"></i></span><strong>${val}</strong></div>`;
const table=(cols,rows)=>`<div class="scroll"><table><thead><tr>${cols.map(c=>`<th scope="col">${c}</th>`).join('')}</tr></thead><tbody>${rows.length?rows.map(r=>`<tr>${r.map(x=>`<td>${x}</td>`).join('')}</tr>`).join(''):`<tr><td colspan="${cols.length}">Aucune ligne pour cette sélection.</td></tr>`}</tbody></table></div>`;
function select(label,id,values,value,change='draw()'){
  return `<label>${label}<select id="${id}" onchange="${change}">${values.map(v=>{
    const [key,caption]=Array.isArray(v)?v:[v,v];
    return `<option value="${esc(key)}" ${value==key?'selected':''}>${esc(caption)}</option>`
  }).join('')}</select></label>`;
}
function show(index){
  page=index;
  draw();
}
function tabs(names){
  document.querySelector('nav').innerHTML=names.map((name,i)=>`<button class="${i===page?'active':''}" aria-pressed="${i===page}" onclick="show(${i})">${name}</button>`).join('');
}
function download(name,rows){
  if(!rows.length) return;
  const keys=Object.keys(rows[0]);
  const csv=[keys,...rows.map(r=>keys.map(k=>r[k]))].map(row=>row.map(val=>{
    let s=String(val??'');
    if(/^[=+@\t\r-]/.test(s)&&isNaN(Number(s))) s="'"+s;
    return '"'+s.replaceAll('"','""')+'"';
  }).join(';')).join('\r\n');
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}));
  a.download=name+'.csv';a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),3000);
}
