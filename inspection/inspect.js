"use strict";
const keys=/*@@index@@*/ {};
const find=id=>document.getElementById(id);
const names=['SCore 3.5.11.1859','NPCCore 3.5.02','Красная миля 0.10.0','HD · 2K','UHD · 4K','Интро'];
const report=(id,style,title,message)=>{
  const row=document.createElement('div'), label=document.createElement('b'), desc=document.createElement('p');
  row.className='row';label.className=style;label.textContent=title;desc.textContent=message;
  row.append(label,desc);find(id).append(row);
};
const install=(...args)=>report('install',...args);
const statusLine=(...args)=>report('runtime',...args);
let sequence=0,record=0;
async function analyze(files) {
 const token=++sequence;
 const view=find('install');view.replaceChildren();
 if (!window.crypto?.subtle){install('warn','Нужен Web Crypto','Открой файл в актуальном Chrome, Edge или Firefox.');return}
 const index=new Map(), lower=new Set();
 for(const f of files) {
   const path=f.webkitRelativePath.split('/').slice(1).join('/');
   if(path){index.set(path,f);lower.add(path.toLowerCase())}
 }
 const present=p=>Array.from(lower).some(n=>n.startsWith(p.toLowerCase()+'/'));
 if(!index.size){install('fail','Папка не прочитана','Выбери папку Mods с тремя распакованными каталогами внутри.');return}
 const nested=Array.from(index.keys()).find(n=>/\/(?:2-redmile|0-score|0-xnpccore|4-redmileintro)\/modinfo\.xml$/i.test(n));
 if(nested) install('warn','Лишняя вложенность','Обнаружен мод внутри дополнительной папки. Проверь, что путь выглядит как Mods/2-RedMile/ModInfo.xml. Убери дубликаты.');
 if(index.has('RedMile.dll'))install('warn','Выбран отдельный мод','Выбери родительскую папку Mods, в которой лежат все три каталога.');
 let count=0, core=0;
 for (const [group,entries] of Object.entries(keys)) {
   const i=count++,title=names[i];
   if(!present(group)){
     if(i<3)install('fail',title+' · нет папки','Нужен каталог '+group+' прямо в Mods. Вариант ModOnly требует отдельной установки зависимостей.');
     else if(i==5)install('','Заставка отключена','Это отдельное дополнение для главного меню.');
     continue;
   }
   const missing=[],different=[],cases=[],unread=[];
   for(const [rel,[bytes,sha]] of Object.entries(entries)){
     const key=group+'/'+rel;
     const f=index.get(key);
     if(!f){(lower.has(key.toLowerCase())?cases:missing).push(rel);continue}
     if(f.size!==bytes){different.push(rel);continue}
     try {
       const hash=await crypto.subtle.digest('SHA-256',await f.arrayBuffer());
       if(token!==sequence)return;
       if(Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('')!==sha)different.push(rel);
     }catch{unread.push(rel)}
   }
   if(token!==sequence)return;
   const issues=[['Нет',missing],['Проверь регистр',cases],['Отличается от сборки',different],['Нет доступа',unread]];
   const total=Object.keys(entries).length,fail=issues.reduce((t,[,a])=>t+a.length,0);
   if(!fail&&i<3)core++;
   const details=issues.filter(([,a])=>a.length).map(([k,a])=>k+' — '+a.slice(0,3).join(', ')+(a.length>3?' и ещё '+(a.length-3):'')+'.').join(' ');
   install(fail?(missing.length?'fail':'warn'):'ok',title+' · '+(total-fail)+' / '+total,details||(i<2?'Ключевые файлы совпали.':i===3||i===4?'Все карты совпали.':'Игровые файлы совпали.'));
 }
 if(!present('2-RedMile/UHD')&&!present('2-RedMile/HD')&&present('2-RedMile'))install('','Стандартные текстуры','Наборы HD и UHD необязательны.');
 if(present('2-RedMile/UHD')&&present('2-RedMile/HD'))install('warn','Установлены оба набора','Для каждой карты игра сначала проверяет UHD, затем HD и стандартный вариант.');
 if(present('3-RedMileRules')) {
   const expected=['ModInfo.xml','Config/buffs.xml','Config/entityclasses.xml'];
   const ok=expected.every(n=>index.has('3-RedMileRules/'+n));
   install(ok?'':'warn','Свои правила',ok?'Есть папка 3-RedMileRules. Сверь её настройки с другими игроками.':'Проверь распаковку правил из START.html.');
 }
 if(core===3)install('ok','Основные файлы совпали','Сохрани 0_TFP_Harmony в папке игры. Запускай V3.5 b16 без Easy Anti-Cheat. Для первой проверки создай новый мир.');
}
function parseLog(s) {
 const p='[RedMile] ';
 const rows=s.split(/\r?\n/).filter(l=>l.includes(p)||l.includes('[RedMileIntro]')).map(l=>l.slice(l.indexOf('[RedMile')));
 const lastInit=rows.findLastIndex(l=>l.startsWith(p+'0.10.0 | tactical encounters loaded'));
 find('runtime').replaceChildren();
 if(!rows.length){statusLine('warn','Метки не найдены','Проверь версию игры, отключение Easy Anti-Cheat и выбор последнего журнала клиента.');return}
 statusLine(lastInit>=0?'ok':'warn','Загрузка 0.10.0',lastInit>=0?'Основной мод запущен.':'Подтверждения запуска в этом фрагменте нет.');
 const hook=rows.slice(0,lastInit>=0?lastInit+1:rows.length).reverse().map(l=>l.match(/NPCCore tactical hooks (\d{1,3}) ready, (\d{1,3}) unavailable/)).find(Boolean);
 if(hook)statusLine(+hook[1]===12&&+hook[2]===0?'ok':'warn','Боевая логика','Обработчиков подключено — '+Number(hook[1])+'. Недоступно — '+Number(hook[2])+'.');
 const current=rows.slice(Math.max(0,lastInit));
 const last=current.findLastIndex(l=>l.includes('wardrobe ready:')||l.includes('custom wardrobe disabled'));
 const line=current[last]||'';
 const maps=line.match(/wardrobe ready: (\d{1,3}) roles \/ (\d{1,3}) maps \/ .*? \/ UHD=(\d{1,3}) HD=(\d{1,3}) \/ far models=(\d{1,3})/);
 if(maps){
    const [roles,all,u,h,far]=maps.slice(1).map(Number);
    const good=roles===8&&all===37&&u+h<=37;
    const pack=u===37?'UHD · 4K':h===37?'HD · 2K':u+h===0?'Стандартные карты':'Смешанные карты';
    statusLine(good?'ok':'warn',pack,'Загружено '+all+' из 37. UHD — '+u+', HD — '+h+', стандартных — '+Math.max(0,all-u-h)+'.');
    statusLine(roles===8&&far===8?'ok':'warn','Модели','Ближних — '+roles+' из 8. Дальних — '+far+' из 8.'+(far===8?'':' При изменении ближних моделей дальние могут отключаться.'));
    const equipped=current.slice(last).some(l=>l.includes('character rig attached:'));
    statusLine(equipped?'ok':'','Первый персонаж',equipped?'Игра закрепила экипировку на скелете.':'После встречи с отрядом проверь журнал ещё раз.');
 }else if(line.includes('disabled'))statusLine('fail','Одежда отключена','Игра оставила базовые костюмы. Сверь файлы и версию игры.');
 else statusLine('','Нет данных о графике','Войди в мир на графическом клиенте и дождись загрузки. Выделенный сервер не рисует экипировку.');
 if(current.some(l=>l.includes('Skipping unreadable')))statusLine('warn','Сработала замена','Игра не прочитала часть дополнительных текстур. Проверь выбранный пакет.');
 const lastMatch=re=>current.slice().reverse().map(l=>l.match(re)).find(Boolean);
 const registry=lastMatch(/registered (\d{1,3}) native posts/);
 if(registry)statusLine('ok','Генерация карты','Найдено готовых застав — '+Number(registry[1])+'. '+(+registry[1]?'Список доступен через redmile posts.':'На старой карте прими задание и выйди на поляну.'));
 const patrol=lastMatch(/patrols=(True|False) trucks=(True|False) interval=(\d{1,3})m drop=(\d{1,3})%/);
 if(patrol)statusLine('ok','Дорога и сбросы',(patrol[1]==='True'?'Дозоры включены, пауза '+Number(patrol[3])+' мин. ':'Дозоры выключены. ')+(patrol[2]==='True'?'Доступен 4×4. ':'Автомашины выключены. ')+'Шанс перехвата '+Number(patrol[4])+'%.');
 const intro=current.filter(l=>l.includes('[RedMileIntro]'));
 if(intro.some(l=>/Missing |Skipping film|playback unavailable/.test(l)))statusLine('warn','Ошибка заставки','Сверь файлы 4-RedMileIntro. Сам ролик можно открыть в MP4.');
 else if(intro.some(l=>/End .*PCM started=True/.test(l)))statusLine('ok','Звук интро','Плеер запустил отдельную дорожку. Если тихо, проверь общую громкость игры и клавишу M.');
 else if(intro.some(l=>/embedded fallback|Soundtrack fallback/.test(l)))statusLine('warn','Звук из видео','Проверь файл 88.7.wav рядом с RedMile.webm.');
 else if(intro.some(l=>/PCM stereo/.test(l)))statusLine('','Плеер интро','Стереодорожка считана. Данных об окончании воспроизведения пока нет.');
 if(current.some(l=>/Outpost register:|Checking backup of outposts:|RWG placement failed:/.test(l)))statusLine('warn','Сохранение застав','Сохрани копию мира и проверь файлы мода перед повторной загрузкой.');
 if(current.some(l=>l.includes('Radio outfit skipped.')))statusLine('warn','Форма Рады','Проверь Gear/Radio.rmc. Пока доступна обычная экипировка.');
}
async function inspectFile(file) {
 const token=++record;
 try {
   if(!file||file.size>64*1024*1024){find('runtime').replaceChildren();statusLine('warn','Большой журнал','Выбери журнал до 64 МиБ от одного запуска игры.');return}
   const text=await file.text();
   if(token===record)parseLog(text);
 }catch{if(token===record){find('runtime').replaceChildren();statusLine('fail','Файл не прочитан','Попробуй копию журнала после закрытия клиента.');}}
}
find('pick').onclick=()=>find('files').click();
find('logpick').onclick=()=>find('log').click();
find('files').onchange=async e=>{
 const input=e.target;if(!input.files.length)return;
 const b=find('pick');b.disabled=true;b.textContent='Сверяю SHA-256…';
 try{await analyze(Array.from(input.files))}catch{install('fail','Не удалось проверить папку','Открой файл в актуальном Chrome или Edge.')}
 finally{input.value='';b.disabled=false;b.textContent='Выбрать Mods'}
};
find('log').onchange=e=>{if(e.target.files.length)inspectFile(e.target.files[0]);e.target.value=''};
find('reset').onclick=()=>{
 sequence++;record++;
 for(const id of ['install','runtime'])find(id).replaceChildren();
 find('files').value=find('log').value='';
};
