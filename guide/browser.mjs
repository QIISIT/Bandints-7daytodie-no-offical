import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {spawn} from 'node:child_process';
import assert from 'node:assert/strict';
const folder=path.resolve('browser');
fs.mkdirSync(folder,{recursive:true});
const chrome=spawn(process.env.CHROMIUM||'chromium',['--headless','--disable-background-networking','--disable-extensions','--disable-sync','--no-first-run','--no-default-browser-check','--disable-gpu','--disable-breakpad','--disable-crash-reporter','--remote-debugging-pipe','--user-data-dir='+path.join(folder,'profile'),'about:blank'],{env:{...process.env,HOME:folder,XDG_CONFIG_HOME:path.join(folder,'config'),XDG_CACHE_HOME:path.join(folder,'cache')},stdio:['ignore','ignore','pipe','pipe','pipe']});
chrome.stderr.pipe(fs.createWriteStream(path.join(folder,'stderr.log')));
let id=0,queue=new Map(),raw='',errors=[];
function issue(method,params={},sessionId){
    return new Promise((ok,bad)=>{
        const seq=++id;
        queue.set(seq,{ok,bad});
        chrome.stdio[3].write(JSON.stringify({id:seq,method,params,sessionId})+'\0');
    });
}
chrome.stdio[4].setEncoding('utf8');
chrome.stdio[4].on('data',d=>{
    raw+=d;let a;
    while((a=raw.indexOf('\0'))>=0){
        const msg=JSON.parse(raw.slice(0,a));raw=raw.slice(a+1);const pair=queue.get(msg.id);
        if(pair){queue.delete(msg.id);if(msg.error)pair.bad(msg.error);else pair.ok(msg.result)}
        if(msg.method==='Runtime.exceptionThrown')errors.push(msg.params.exceptionDetails.exception?.description||msg.params.exceptionDetails.text);
    }
});
const timeout=setTimeout(()=>{chrome.kill();process.exit(2);},25000);
const interval=ms=>new Promise(ok=>setTimeout(ok,ms));
try{
 const out=path.join(folder,'download');fs.mkdirSync(out,{recursive:true});
 const rules=path.join(out,'3-RedMileRules.zip');
 fs.rmSync(rules,{force:true});
 await issue('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:out});
 const {targetId}=await issue('Target.createTarget',{url:'about:blank'});
 const {sessionId}=await issue('Target.attachToTarget',{targetId,flatten:true});
 const cmd=(m,p)=>issue(m,p,sessionId);
 const evaluate=async expression=>{const r=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true,userGesture:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception.description);return r.result.value;};
 await cmd('Runtime.enable');await cmd('Page.enable');
 await cmd('Page.navigate',{url:pathToFileURL(path.resolve('START.html')).href});
 for(let i=0;i<80;i++){if(await evaluate("document.readyState==='complete'&&!!document.querySelector('#skillOut')"))break;await interval(60)}
 for (const [width,height,anchor] of [[2560,1440,'quality'],[3840,2160,'forts'],[320,730,'quality'],[1260,795,'top'],[1280,790,'tune'],[1100,790,'forts'],[390,850,'top'],[360,780,'tune'],[320,724,'radio'],[360,820,'admin'],[1440,930,'admin'],[1440,940,'radio'],[360,800,'crew'],[1400,910,'crew']]){
    await cmd('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width<600});
    await evaluate('document.getElementById("'+anchor+'").scrollIntoView({block:"start"});document.fonts.ready.then(()=>true)');
    await interval(80);
    const state=await evaluate(`[document.documentElement.scrollWidth,innerWidth,document.querySelector('#skillOut').innerText,Array.from(document.images).every(im=>im.complete&&im.naturalWidth>0),document.querySelector('[aria-pressed="true"]')?.dataset.profile]`);
    console.log(width,anchor,state);
    const snap=await cmd('Page.captureScreenshot',{format:'png',fromSurface:true});
    fs.writeFileSync(folder+'/'+anchor+width+'.png',Buffer.from(snap.data,'base64'));
    assert.ok(state[0]<=state[1]+1);assert.equal(state[2],'АССЫ');assert.ok(state[3]);assert.equal(state[4],'normal');
 }
 for (let j=0;j<3;j++){
    assert.ok(await evaluate(`document.querySelectorAll("[data-site]")[${j}].click();document.querySelector("dialog").open`));
    await interval(90);
    assert.ok(await evaluate('document.querySelector("dialog img").naturalWidth>900'));
    assert.equal(await evaluate('document.querySelector("#hidePhoto").click();document.querySelector("dialog").open'),false);
 }
 for (const [word,n] of [['tp',5],['нет_такой_команды',0],['напарник',6],['',30]]){
   const display=await evaluate(`(()=>{let input=document.querySelector('#findCmd');input.value=${JSON.stringify(word)};input.dispatchEvent(new Event("input"));return [document.querySelectorAll('.entry:not([hidden])').length,document.querySelector('#noCmd').hidden]})()`);
   console.log('filter',word,display);
   const total=await evaluate("Array.from(document.querySelectorAll('.entry')).filter(x=>x.textContent.toLowerCase().includes("+JSON.stringify(word)+")).length");
   assert.deepEqual(display,[total,!!total]);assert.ok(word?true:total>=28);
 }
 const shut=await evaluate(`(()=>{const el=document.querySelector('#fortMode');el.value=0;el.dispatchEvent(new Event('input'));return ['sites','raids','moon','cap'].every(k=>document.getElementById(k).disabled)})()`);
 assert.equal(shut,true);await evaluate('document.getElementById("reset").click()');
 const label=await evaluate(`document.querySelector('[data-profile="extreme"]').click();document.querySelector('#onlyMile').click();document.querySelector('#download').click();document.querySelector('#feedback').textContent`);
 console.log(errors,label);assert.ok(label.includes('3-RedMileRules.zip'));
 for(let j=0;j<100&&!fs.existsSync(rules);j++)await interval(32);
 assert.deepEqual(fs.readFileSync(rules),fs.readFileSync('tmp/extreme-only.zip'));
 let values=await evaluate(`$('#fortMode').value='0';$('#fortMode').dispatchEvent(new Event('input'));[...currentValues(),...postValues(),$('#days').disabled,$('#onlyMile').checked]`);
 assert.deepEqual(values,[3,6,2,6,3,0,520,5,true,true]);
 values=await evaluate(`$('#reset').click();[...currentValues(),...postValues(),$('#days').disabled,$('#onlyMile').checked]`);
 assert.deepEqual(values,[1,2,6,15,3,1,520,5,false,false]);
 assert.deepEqual(errors,[]);console.log('PASS desktop/mobile/download/disable/reset');
}finally{clearTimeout(timeout);await issue('Browser.close').catch(()=>{});}
