const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const base=path.join(__dirname,'../docs/3d'),source=JSON.parse(fs.readFileSync(path.join(base,'source-cases.json'))),stories=JSON.parse(fs.readFileSync(path.join(base,'season-stories.json'))),tasks=require(path.join(base,'season-tasks.js'));
function setup(id){const C={...stories[id],source:source[id]},S={extra:{},steps:[]};tasks.init(S,C);return{C,S};}
function plans(S,C){for(const key of C.plan){const r=tasks.action({dataset:{task:'plan',key}},S,C);assert(!r.error,r.error);}}
const quiz={4:[0,1,2,0,1,2],5:[1,0,1,0,1],6:[1,0,1,0,1,1],7:[1,0,1,1,1,0],8:[1,0,1,1,0,0]};
for(const id of [4,5,6,7,8]){
 const {C,S}=setup(id);assert(!tasks.validate('sw',S,C),'unfinished software must fail');assert(!tasks.validate('dt',S,C),'unfinished data must fail');plans(S,C);
 if(id===4){C.source.APPS.forEach((a,i)=>S.extra.perms[i]=[...a.need]);S.extra.order=[0,1,2,3,4,5];}
 if(id===5){S.extra.risk=[1,2,3];assert(tasks.validate('hw',S,C));S.extra.risk=[1,2,3,4];assert(!tasks.validate('hw',S,C));S.extra.zones={0:'of',1:'of',2:'of',3:'gu',4:'iot',5:'iot',6:'iot'};S.extra.traffic=[2,4];S.extra.trafficProof='0';}
 if(id===6){S.extra.differences=[1,2,3,4,5];S.extra.proof='2';S.extra.paths={0:'0',1:'1',2:'2'};}
 if(id===7){S.extra.sources={0:'1',1:'2',2:'3',3:'4',4:'5',5:'6',6:'0'};S.extra.order=[0,1,2,3,4,5,6,7,8,9];}
 if(id===8){S.extra.differences=[1,2,3,4];S.extra.proof='1';for(let i=0;i<5;i++)for(let j=0;j<3;j++)S.extra.matrix[i+'_'+j]=i===0&&j<2?'✓':'—';}
 quiz[id].forEach((v,i)=>S.extra.quiz[i]=String(v));
 assert(tasks.validate('sw',S,C),'valid software: '+id);assert(tasks.validate('dt',S,C),'valid data: '+id);
 S.extra.quiz[0]='invalid';assert(!tasks.validate('dt',S,C),'wrong inference must fail: '+id);
}
{
 const {C,S}=setup(4);const before=JSON.stringify(S.extra.perms);assert(tasks.action({dataset:{task:'permission',key:'0',value:'sms'}},S,C).error);assert.equal(JSON.stringify(S.extra.perms),before,'no changes before image');
 assert(tasks.action({dataset:{task:'plan',key:'M4'}},S,C).error,'password before snapshot rejected');
}
{
 const {C,S}=setup(6);plans(S,C);S.extra.differences=[1,2,3,4,5];S.extra.proof='0';assert(!tasks.validate('sw',S,C),'matching icon is not proof');
}
console.log('PASS: all five cases, distinct tasks, valid/invalid conclusions, snapshot order, Wi-Fi, permissions, traffic, signatures, sources, matrix');

{
 const {C,S}=setup(4);
 let ui=tasks.render('sw',S,C);
 assert(ui.indexOf('data-key="M3"')<ui.indexOf('data-task="permission"'),'snapshot action is before permissions');
 assert.equal((ui.match(/data-task="permission" disabled/g)||[]).length,25,'all permission buttons visibly locked until snapshot');
 for(const key of ['M1','M2','M3'])assert(!tasks.action({dataset:{task:'plan',key}},S,C).error);
 ui=tasks.render('sw',S,C);
 assert(!ui.includes('data-task="permission" disabled'),'snapshot unlocks controls');
 const toggle={dataset:{task:'permission',key:'0',value:'sms'}};
 assert(!tasks.action(toggle,S,C).error);assert(!S.extra.perms[0].includes('sms'),'extra permission can be disabled');
 tasks.action(toggle,S,C);assert(S.extra.perms[0].includes('sms'),'permission can be re-enabled');
 const restored=JSON.parse(JSON.stringify(S));tasks.init(restored,C);
 assert(restored.steps.includes('M3'));assert(restored.extra.perms[0].includes('sms'),'saved state survives reload');
 console.log('PASS: scene 4 visible lock, preparation order, unlock, toggles and restored progress');
}
