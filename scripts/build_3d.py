"""Build three 3D wrappers, retaining the original scene engines and stories.

Run from any directory: python scripts/build_3d.py
The iframe uses srcdoc so progress survives room changes and shares origin with
the outer Telegram window. No token or server secret is present in the pages.
"""
from pathlib import Path
import html
import re
import json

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

def original(number, title):
    stories = json.loads((ASSETS / 'stories.json').read_text(encoding='utf-8'))
    stories.update(json.loads((ASSETS / 'season-stories.json').read_text(encoding='utf-8')))
    sources = json.loads((ASSETS / 'source-cases.json').read_text(encoding='utf-8'))
    pack = stories[str(number)]
    pack['source'] = sources[str(number)]
    payload = json.dumps(pack, ensure_ascii=False).replace('</', '<\\/')
    inner = ("<!doctype html><html lang=\"ru\"><head><meta charset=\"utf-8\">"
             "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
             "<title>" + html.escape(title) + "</title>"
             "<link rel=\"stylesheet\" href=\"3d/case-ui.css?v=season-1\"></head><body>"
             "<main id=\"app\"></main><div id=\"toast\" role=\"status\"></div>"
             "<dialog id=\"document\"><div id=\"document-content\"></div></dialog>"
             "<script>window.CASE=" + payload + ";</script>"
             "<script src=\"3d/season-tasks.js?v=permissions-2\"></script>"
             "<script src=\"3d/case-ui.js?v=season-1\"></script></body></html>")
    wrap(inner, number, title, f'scene-{number:02}-3d.html')

if __name__ == '__main__':
    night()
    original(2, 'Ноутбук без владельца')
    original(3, 'Обновление, которое открыло дверь')
    for number, title in [(4, 'Телефон сотрудника'), (5, 'Гостевая сеть'), (6, 'Двойник приложения'), (7, 'Склеенные следы'), (8, 'Свой среди своих')]:
        original(number, title)
    print('Built all eight season-one 3D scenes.')
