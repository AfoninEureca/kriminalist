"""Build three 3D wrappers, retaining the original scene engines and stories.

Run from any directory: python scripts/build_3d.py
The iframe uses srcdoc so progress survives room changes and shares origin with
the outer Telegram window. No token or server secret is present in the pages.
"""
from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
ASSETS = DOCS / '3d'

def wrap(inner, number, title, filename):
    inner = inner.replace('},location.origin)', "},window.parent.location.origin==='null'?'*':window.parent.location.origin)")
    shell = (ASSETS / 'shell.html').read_text(encoding='utf-8')
    shell = shell.replace('__CASE_HTML__', html.escape(inner, quote=True))
    shell = shell.replace('__SCENE__', str(number)).replace('__CASE_TITLE__', html.escape(title))
    (DOCS / filename).write_text(shell, encoding='utf-8')

def night():
    inner = (ASSETS / 'night-case.html').read_text(encoding='utf-8')
    inner = inner.replace('Скопировать протокол', 'Отправить боту на проверку')
    inner = inner.replace('Протокол можно отправить боту обычным сообщением. Новый эпизод хранит прогресс на этом устройстве; баллы старых сцен не изменяются.',
        'Откройте игру через «🎮 Играть» в чате с ботом. После отправки Telegram закроет игру, а бот пришлёт результат проверки. Для сцены 1 нужен обновлённый bot.py.')
    start = inner.index("case 'export':")
    end = inner.index("break;}});", start)
    inner = inner[:start] + """case 'export':{
      if(!S.finished||!C.ready(S))return;
      const payload={t:'run',s:1,w:S.finished.correct?1:0,st:S.finished.stars,p:protocol(),schema:'night-v1',
       checks:{act:S.act,labs:S.labs,hwSeen:S.hwSeen,swSteps:S.swSteps,order:S.order,answer:S.answer,supports:S.supports,mistakes:S.mistakes}};
      window.parent.postMessage({type:'night-protocol',payload},location.origin);
    }""" + inner[end:]
    inner = inner.replace('setSound();render();', """
window.addEventListener('message',e=>{if(e.source!==window.parent||e.data?.type!=='night-protocol-status')return;const el=document.getElementById('telegram-status');if(el)el.textContent=e.data.message;toast(e.data.message);});
setSound();render();""")
    inner = inner.replace('После назначения переключитесь в «Мир инженера» сверху.', 'После назначения вернитесь на карту и пройдите в лаборатории.')
    wrap(inner, 1, 'Ночной доступ', 'scene-night-access-3d.html')

THEME = """<style>
:root{--bg:#101b25;--paper:#182b38;--ink:#e7eff0;--ink2:#a9bec9;--rule:#415866;--sig:#c8df8a;--card:#1c3342;color-scheme:dark}
body{background:#101b25!important;color:#e7eff0!important;font-family:system-ui,sans-serif}
.page{max-width:1300px;margin:auto}.tabs,.stamp,.facil{display:none!important}.poster{padding:12px!important}.sheet{background:#172a37!important;color:#e7eff0;border-color:#415866!important;border-radius:12px}
.ph{background:#1b3343!important;color:#e7eff0}.pnl{background:#1a2f3d!important;border-color:#415866!important}.btn,.chip,.rrow{color:#e7eff0;background:#243f50;border-color:#486373}.btn:hover,.chip:hover,.rrow:hover{border-color:#c8df8a}.body.b-eng{display:block!important}.bench,.proto{margin-bottom:20px}
.scroll{max-height:none!important}.ttl{font-size:clamp(24px,4vw,38px)!important}.sub,.fine,small{color:#adbfca}.banner{background:#203a44;color:#e7eff0}.map{background:#142836}textarea,select{background:#142836;color:#e7eff0;border-color:#486373}
.protocol-send{background:#c8df8a!important;color:#19251c!important;border:0;border-radius:8px;padding:14px 20px;font-weight:700;font-size:15px;margin:14px 0}.lab-return{padding:12px 18px;border:1px solid #9db5c4;border-radius:8px;background:#203c4d;color:#e7eff0;font-size:14px;margin:12px}#send-state{font-size:14px;color:#c8df8a;padding:10px}
</style>"""

def original(number, title):
    original = (DOCS / f'scene-{number:02}.html').read_text(encoding='utf-8')
    if number == 2:
        original = original.replace('предприятие из дела о камере', 'предприятие из дела «Ночной доступ»')
    # Telegram runs in the outer page, never inside the embedded game.
    original = re.sub(r'<script src="(?:https://telegram.org/js/telegram-web-app.js|tg.js)"></script>', '', original)
    original = original.replace('</head>', THEME + '</head>')
    hook = """
const mapSaveKey='kontur.3d.scene.__NUM__.v1';
const encode=(_k,v)=>v instanceof Set?{__set:[...v]}:v;
const decode=(_k,v)=>v&&Array.isArray(v.__set)?new Set(v.__set):v;
function mapSave(){try{localStorage.setItem(mapSaveKey,JSON.stringify({G,E},encode));}catch(e){}}
function mapRestore(){try{const saved=JSON.parse(localStorage.getItem(mapSaveKey),decode);if(saved&&saved.G&&saved.E&&saved.G.conf instanceof Set&&saved.E.hw.seen instanceof Set){G=saved.G;E=saved.E;G.run=false;}}catch(e){}}
function mapReport(){
 const prot=document.getElementById('d-prot');if(!G.over||!prot){toast('Сначала завершите дело сыщика.');return;}
 if(![E.hw.done,E.sw.done,E.dt.done].every(Boolean)){toast('Сначала завершите аппаратную, программную проверку и проверку данных.');return;}
 const st=document.querySelector('#v-detective .stars');const m=st&&/(\\d)\\s*из\\s*3/.exec(st.getAttribute('aria-label')||'');
 let payload={t:'run',s:__NUM__,w:G.over==='win'?1:0,st:m?+m[1]:0,p:protocol()+'\\nЛаборатории: '+[E.hw.done,E.sw.done,E.dt.done].filter(Boolean).length+'/3'};
 mapSave();window.parent.postMessage({type:'night-protocol',payload},location.origin);
}
let mapLab='hw';
function mapFilter(){
 document.querySelectorAll('#v-engineer .bench').forEach(section=>{section.hidden=!section.querySelector('#e-'+mapLab);});
 document.querySelectorAll('[data-act="copy"]').forEach(b=>{b.textContent='Отправить боту на проверку';b.classList.add('protocol-send');b.disabled=![E.hw.done,E.sw.done,E.dt.done].every(Boolean);b.title=b.disabled?'Сначала завершите три лаборатории':'';});
}
document.addEventListener('click',e=>{const b=e.target.closest('[data-act="copy"]');if(b){e.preventDefault();e.stopImmediatePropagation();mapReport();}},true);
window.addEventListener('message',e=>{
 if(e.source!==window.parent)return;
 if(e.data?.type==='night-protocol-status'){document.getElementById('send-state').textContent=e.data.message;toast(e.data.message);return;}
 if(e.data?.type!=='night-map-open')return;
 const engineer=e.data.role==='engineer';mapLab=['hw','sw','dt'].includes(e.data.lab)?e.data.lab:'hw';route(engineer?'engineer':'detective');mapFilter();
});
document.addEventListener('click',()=>{queueMicrotask(()=>{mapSave();mapFilter();});});
document.addEventListener('change',mapSave);
setInterval(mapSave,2000);
""".replace('__NUM__', str(number))
    init = 'freshE(); fresh(); renderP(); renderE(); render();'
    assert init in original, f'Unknown scene initialization: {number}'
    original = original.replace(init, hook + '\nfreshE(); fresh(); mapRestore(); renderP(); renderE(); render(); mapFilter();')
    original = original.replace('</body>', '''<div id="send-state" role="status"></div><button class="lab-return" id="map-return">Вернуться на карту</button><script>document.getElementById('map-return').onclick=function(){window.parent.postMessage({type:'night-map-close'},location.origin);};</script></body>''')
    wrap(original, number, title, f'scene-{number:02}-3d.html')

if __name__ == '__main__':
    night()
    original(2, 'Ноутбук без владельца')
    original(3, 'Обновление, которое открыло дверь')
    print('Built Night Access and original scenes 2, 3 in 3D.')
