const f=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const js=f.readFileSync("controls.js","utf8");
vm.runInThisContext(js);
f.mkdirSync("tmp",{recursive:true});
for (const [key,v] of [...Object.entries(profiles),['off',[0,0,1,45,1]],['custom',[1.5,8,30,5,3]]]){
  for(const only of [true,false]){
    const archive=pack(parameters(...v,only,...(key==='off'?[0,240,1]:key==='custom'?[2,2200,60]:[])));
    f.writeFileSync("tmp/"+key+(only?'-only':'')+".zip",archive);
  }
}
assert.throws(()=>parameters(4,0,1,5,2,false));
assert.throws(()=>parameters(NaN,4,10,10,2,false));
assert.throws(()=>parameters(-1,0,0,0,2,false));
console.log("OK controls.js");

assert.throws(()=>parameters(1,2,6,15,4,false));

assert.throws(()=>parameters(1,2,6,15,2,false,3,240,1));
assert.throws(()=>parameters(1,2,6,15,2,false,1,120,1));
assert.throws(()=>parameters(1,2,6,15,2,false,1,520,61));
