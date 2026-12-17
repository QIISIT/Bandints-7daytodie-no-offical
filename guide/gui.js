const $=s=>document.querySelector(s);
const $$=s=>Array.from(document.querySelectorAll(s));
const camps = ['fortMode','spacing','days'].map(k=>$('#'+k));
function postValues(){return camps.map(el=>Number(el.value))}
const controls=['rate','chance','level','quiet','skill'].map(k=>$('#'+k));
function currentValues(){return controls.map(c=>Number(c.value))}
function label(){
  const values=currentValues(), [rate,chance,level,minutes,skill]=values;
  ['×'+String(rate).replace('.',','), chance+'%', level+' ур.', minutes+' мин',['','База','Ветераны','Ассы'][skill]].forEach((x,i)=>{
    $('#'+controls[i].id+'Out').textContent=x;
  });
  $$('[data-profile]').forEach(b=>{
    const matches=profiles[b.dataset.profile].every((v,i)=>v===values[i]);
    b.setAttribute('aria-pressed',String(matches));
  });
  $('#rateInfo').textContent=rate===0?'Случайные патрули «Красной мили» отключены. Вызовы, лагерь и налёты доступны.':'При выборе группы днём шанс встретить бойца в торговом квартале леса — '+num(5*rate)+'%, в пустоши — '+num(17*rate)+'%.';
  const muted=chance===0;
  $('#level').disabled=muted;
  $('#quiet').disabled=muted;
  $('#chanceInfo').textContent=muted?'Засады после убийства зомби отключены.':'С '+level+'-го уровня после убийства зомби под открытым небом есть шанс '+chance+'% нарваться на засаду. Новая попытка через '+minutes+' мин после срабатывания.';
  $('#skillInfo').textContent=['','Стандартные поправки NPCCore к стрельбе. Оружие и броня остаются у бойцов.','Ветераны быстрее целятся, передают последнюю видимую позицию и обходят при поддержке напарника.','Ассы чаще меняют позицию и быстрее открывают огонь. Особенно опасны на открытом месте.'][skill];
  const [mode,spacing,days]=postValues();
  $('#spacing').disabled=$('#days').disabled=mode===0;
  $('#daysOut').textContent=days+' дн.';
  $('#spacingOut').textContent=num(spacing)+' м';
  $('#fortInfo').textContent=mode===0?'Новые заставы отключены. Уже поставленные блоки остаются в мире.':(mode===1?'Гарнизоны появляются с 4-го уровня. Приёмник доступен и раньше.':'Заставы появляются только при включении приёмника.')+' Между ними будет не меньше '+spacing+' м. После зачистки смена может вернуться через '+days+' игровых суток.';
  $('#feedback').textContent='';
}
function num(x){return x.toLocaleString('ru-RU',{maximumFractionDigits:2})}
$$('[data-profile]').forEach(button=>button.addEventListener('click',()=>{
  const vals=profiles[button.dataset.profile];
  controls.forEach((c,i)=>c.value=vals[i]);
  label();
}));
[...controls,...camps].forEach(c=>c.addEventListener('input',label));
$('#onlyMile').addEventListener('change',label);
$('#reset').addEventListener('click',()=>{
  $('#onlyMile').checked=false;
  camps.forEach((el,i)=>el.value=[1,520,5][i]);
  $('[data-profile="normal"]').click();
});
$('#download').addEventListener('click',()=>{
  const bytes=pack(parameters(...currentValues(),$('#onlyMile').checked,...postValues()));
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([bytes],{type:'application/zip'}));
  a.download='3-RedMileRules.zip';document.body.append(a);a.click();
  a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),15000);
  $('#feedback').textContent='Распакуй 3-RedMileRules.zip в Mods. Если настройки уже были, замени их папку целиком.';
});
$$('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{
  const code=b.previousElementSibling,text=code.textContent;let ok=false;
  try{await navigator.clipboard.writeText(text);ok=true}catch(e){
    const range=document.createRange(),sel=window.getSelection();
    range.selectNodeContents(code);sel.removeAllRanges();sel.addRange(range);
    try{ok=document.execCommand('copy')}catch(e){}
  }
  b.textContent=ok?'Готово':'Ctrl + C';
  setTimeout(()=>b.textContent='Копировать',1800);
}));
label();
const photo=$('#siteView');
photo.querySelector('img').src=$('[data-site] img').src;
$$('[data-site]').forEach(button=>button.addEventListener('click',()=>{
  const original=button.querySelector('img'),view=photo.querySelector('img');
  view.src=original.src;
  view.alt=original.alt;
  photo.showModal();
}));
$('#hidePhoto').addEventListener('click',()=>photo.close());
photo.addEventListener('click',event=>{if(event.target===photo)photo.close()});
