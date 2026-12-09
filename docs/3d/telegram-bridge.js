/* Transport only. Sending is available for Telegram reply-keyboard launches. */
(()=>{'use strict';
const frame=document.querySelector('iframe');let pending=false;
function reply(message){frame.contentWindow.postMessage({type:'night-protocol-status',message},location.origin);}
function send(payload,tg){
 if(!tg||tg.platform==='unknown')return 'Откройте игру в Telegram кнопкой «🎮 Играть» под полем ввода бота. В браузере отправка недоступна.';
 if(tg.initDataUnsafe&&tg.initDataUnsafe.query_id)return 'Для отправки откройте игру кнопкой «🎮 Играть» под полем ввода, а не кнопкой меню Telegram.';
 const expected=Number(document.body.dataset.scene);
 if(!payload||payload.t!=='run'||payload.s!==expected)return 'Номер сцены не совпадает. Обновите игру.';
 let data={...payload,p:String(payload.p||'').slice(0,3000)};let json=JSON.stringify(data);
 while(new Blob([json]).size>4000&&data.p.length>100){data.p=data.p.slice(0,Math.floor(data.p.length*.75));json=JSON.stringify(data);}
 if(new Blob([json]).size>4096)return 'Протокол слишком большой. Попробуйте обновить игру.';
 try{tg.sendData(json);return null;}catch(e){return 'Telegram не принял протокол. Закройте игру и откройте её кнопкой «🎮 Играть». Прогресс сохранён.';}
}
window.addEventListener('message',e=>{
 if(e.source!==frame.contentWindow||e.origin!==location.origin||e.data?.type!=='night-protocol')return;
 if(pending)return;pending=true;const error=send(e.data.payload,window.Telegram&&window.Telegram.WebApp);
 if(error){pending=false;reply(error);}else{reply('Передаю протокол в Telegram. Результат проверки придёт сообщением от бота.');setTimeout(()=>{pending=false;},4000);}
});
try{const tg=window.Telegram&&Telegram.WebApp;if(tg){tg.ready();tg.expand();tg.setHeaderColor('#101c2b');tg.setBackgroundColor('#101c2b');if(tg.disableVerticalSwipes)tg.disableVerticalSwipes();tg.BackButton.show();tg.BackButton.onClick(()=>{const d=document.querySelector('#station');if(d.open)document.querySelector('#close-station').click();else location.href='index.html?v=3d-protocol-2';});}}catch(e){}
})();
