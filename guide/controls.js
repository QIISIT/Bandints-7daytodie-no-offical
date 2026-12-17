const encoder = new TextEncoder();
const profiles = {
  calm: [0.5, 1, 12, 25, 1],
  veterans: [1, 2, 6, 15, 2],
  normal: [1, 2, 6, 15, 3],
  hard: [2, 4, 4, 10, 3],
  extreme: [3, 6, 2, 6, 3]
};
const weights = {Pine:5, Ash:9, Sand:12, Snow:13, Waste:17, Night:8};
const worldDefaults=[-1, 1, 12, 6, 1, 70, 1, 1, 0];
const worldBounds=[[-1, 36], [0, 1], [3, 90], [1, 120], [0, 1], [0, 100], [0, 1], [0, 1], [0, 128]];
const worldProps=['RMPatrols', 'RMPatrolMinutes', 'RMPatrolLevel', 'RMTrucks', 'RMDropChance', 'RMBaseWars', 'RMBaseMoon', 'RMMoonMax'];
function parameters(rate, chance, level, quiet, skill, onlyMile, forts=1, spacing=520, days=5, world=worldDefaults) {
  const valid = (v,min,max) => Number.isFinite(v) && v>=min && v<=max;
  if (!valid(rate,0,3)||!valid(chance,0,8)||!valid(level,1,30)||!valid(quiet,5,45)||!valid(skill,1,3)||![level,chance,quiet,skill].every(Number.isInteger)) throw Error("Значение вне диапазона");
  if(!valid(forts,0,2)||!valid(spacing,240,2200)||!valid(days,1,60)||![forts,spacing,days].every(Number.isInteger)) throw Error("Настройки застав вне диапазона");
  if(!Array.isArray(world) || world.length!==worldBounds.length || !worldBounds.every(([min,max],i)=>Number.isInteger(world[i]) && valid(world[i],min,max)))throw Error("Некорректные настройки мира");
  const files = {};
  const xml = (s) => '<?xml version="1.0" encoding="UTF-8"?>\n'+s+'\n';
  const add = (name, lines) => {
    if(lines.length)files['3-RedMileRules/Config/'+name+'.xml']=xml('<configs>\n  '+lines.join('\n  ')+'\n</configs>');
  };
  files['3-RedMileRules/ModInfo.xml'] = xml('<xml>\n  <Name value="3-RedMileRules" />\n  <DisplayName value="Red Mile | Правила встречи" />\n  <Description value="Red Mile 0.10.0 settings. Patrol x'+rate+', chance '+chance+'%, level '+level+', delay '+quiet+' min. Skill '+skill+'." />\n  <Author value="Red Mile" />\n  <Version value="0.10.0.0" />\n</xml>');
  const sites=forts===0?0:world[0];
  files['3-RedMileRules/WorldGeneration.xml']=xml('<RedMileWorld sites="'+sites+'" />');
  const set=(path,v)=>'<set xpath="'+path+'">'+v+'</set>';
  const stem="/entity_classes/entity_class[@name='rmRunner']/property";
  add('entityclasses',[
    ...worldProps.map((k,i)=>set(stem+"[@name='"+k+"']/@value",world[i+1])),
    set(stem+"[@name='RMForts']/@value",forts),
    set(stem+"[@name='RMFortSpacing']/@value",spacing),
    set(stem+"[@name='RMFortDays']/@value",days),
    set(stem+"[@name='RMAmbushLevel']/@value",level),
    set(stem+"[@name='RMAmbushChance']/@value",chance),
    set("/entity_classes/entity_class[starts-with(@name,'rm')]/property[@name='RMSkill']/@value",skill)
  ]);
  add('buffs',[set("/buffs/buff[@name='rmQuiet']/duration/@value",quiet*60)]);
  const spawns=[];
  if(rate===0) spawns.push(`<remove xpath="/spawning/biome/spawn[starts-with(@entitygroup,'rmMile')]" />`);
  else add('entitygroups',Object.entries(weights).map(([key,w])=>
    set("/entitygroups/entitygroup[@name='rmMile"+key+"']/e[@n='none']/@p", (100/rate-w).toFixed(4).replace(/\.?0+$/,''))));
  if(onlyMile) spawns.push(`<remove xpath="/spawning/biome/spawn[starts-with(@entitygroup,'npcSdcsBanditGroup')]" />`);
  add('spawning',spawns);
  return files;
}
function crc32(bytes) {
  let crc=0xffffffff;
  for(const value of bytes) {
    crc^=value;
    for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xEDB88320:0);
  }
  return (crc^0xffffffff)>>>0;
}
// ZIP without compression. All content is generated locally and consists of short UTF-8 XML files.
function pack(files) {
  let data=[], directory=[];
  const u16=n=>[n&255,(n>>>8)&255];
  const u32=n=>[...u16(n),...u16(n>>>16)];
  const count=Object.keys(files).length;
  for(const [file,source] of Object.entries(files)) {
    const key=encoder.encode(file), bytes=encoder.encode(source);
    const h=[...u16(20),...u16(0x800),...u16(0),...u16(0),...u16(((2026-1980)<<9)|(12<<5)|17),
      ...u32(crc32(bytes)),...u32(bytes.length),...u32(bytes.length),...u16(key.length),...u16(0)];
    directory.push(...u32(0x02014b50),...u16(20),...h,...u16(0),...u16(0),...u16(0),...u32(0),...u32(data.length),...key);
    data.push(...u32(0x04034b50),...h,...key,...bytes);
  }
  return new Uint8Array([...data,...directory,...u32(0x06054b50),0,0,0,0,...u16(count),...u16(count),...u32(directory.length),...u32(data.length),0,0]);
}
