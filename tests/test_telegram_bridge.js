const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const code=fs.readFileSync(require('node:path').join(__dirname,'../docs/3d/telegram-bridge.js'),'utf8');
function boot(tg){const events={},sent=[],feedback=[];const child={postMessage:x=>feedback.push(x)};const frame={contentWindow:child};const context={Blob,location:{origin:'https://example.test'},setTimeout:()=>{},document:{body:{dataset:{scene:'81'}},querySelector:s=>s==='iframe'?frame:{}},window:{Telegram:tg?{WebApp:{...tg,sendData:x=>sent.push(x)}}:undefined,addEventListener:(n,f)=>events[n]=f}};context.Telegram=context.window.Telegram;vm.runInNewContext(code,context);return{sent,feedback,fire:(data,source=child)=>events.message({source,origin:'https://example.test',data:{type:'night-protocol',payload:data}})};}
const payload={t:'run',s:81,p:'учебный протокол',st:3};
let c=boot({platform:'android',initData:'',initDataUnsafe:{}});c.fire(payload);assert.equal(c.sent.length,1);assert.equal(JSON.parse(c.sent[0]).s,81);c.fire(payload);assert.equal(c.sent.length,1,'prevent double-click');
c=boot(null);c.fire(payload);assert.equal(c.sent.length,0);assert.match(c.feedback[0].message,/Telegram/);
c=boot({platform:'android',initDataUnsafe:{query_id:'test'}});c.fire(payload);assert.equal(c.sent.length,0);assert.match(c.feedback[0].message,/под полем ввода/);
c=boot({platform:'android',initDataUnsafe:{}});c.fire(payload,{});assert.equal(c.sent.length,0,'reject unrelated iframe');c.fire({...payload,s:2});assert.equal(c.sent.length,0,'reject wrong scene');
c=boot({platform:'android',initDataUnsafe:{}});c.fire({...payload,p:'данные'.repeat(5000)});assert.equal(c.sent.length,1);assert(Buffer.byteLength(c.sent[0],'utf8')<=4096);
console.log('PASS: keyboard launch with empty initData, sendData, no-Telegram fallback, menu launch, source, scene, size, double click');
