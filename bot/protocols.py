"""Checks the submitted answers, not a client-supplied score.

The game is browser-based. These checks validate the submitted result; they are
not proof that every action was performed in order by a human.
"""
import json

def check_night_protocol(data):
    if not isinstance(data, dict) or data.get('schema') != 'night-v1':
        raise ValueError('Обновите 3D-сцену: формат протокола не поддерживается.')
    c = data.get('checks')
    if not isinstance(c, dict) or c.get('act') is not True:
        raise ValueError('Протокол неполный: нет акта.')
    labs = c.get('labs')
    if not isinstance(labs, dict) or not all(labs.get(k) is True for k in ('hw', 'sw', 'dt')):
        raise ValueError('Завершите все три лаборатории.')
    seen = c.get('hwSeen')
    if not isinstance(seen, list) or sorted(seen) != ['ports', 'seal', 'serial']:
        raise ValueError('Аппаратная проверка неполная.')
    if c.get('swSteps') != ['capture', 'copy', 'analyze']:
        raise ValueError('Нарушен порядок сохранения программных следов.')
    if c.get('order') != ['draft', 'request', 'read', 'send']:
        raise ValueError('Хронология не подтверждена.')
    answer = c.get('answer')
    if answer not in ('export', 'anna', 'sale'):
        raise ValueError('Выберите заключение.')
    allowed = {'brief', 'access', 'mail', 'badge', 'job', 'delivery', 'policy', 'revision', 'lab-hw', 'lab-sw', 'lab-dt'}
    evidence = c.get('supports')
    if not isinstance(evidence, list) or len(evidence) != 3 or not all(isinstance(x, str) for x in evidence):
        raise ValueError('Нужно три разных доказательства.')
    if len(set(evidence)) != 3 or not set(evidence) <= allowed:
        raise ValueError('Неизвестные или повторные доказательства.')
    mistakes = c.get('mistakes')
    if type(mistakes) is not int or not 0 <= mistakes <= 10000:
        raise ValueError('Некорректный счётчик ошибок.')
    supported = any(set(group) <= set(evidence) for group in (
        ('access', 'job', 'delivery'), ('lab-hw', 'lab-sw', 'lab-dt')))
    win = int(answer == 'export')
    stars = (3 if supported and mistakes == 0 else 2) if win else 0
    reason = ('Причина установлена: автоматический экспорт на несогласованный адрес; умысел не доказан.' if win else
              'Заключение не подтверждено: технический профиль не доказывает личный вход, а совпадение файла — продажу.')
    if win and not supported:
        reason += ' Вывод верный, но выбранные доказательства не образуют полную цепочку.'
    protocol = reason + '\nОтветы: ' + json.dumps(c, ensure_ascii=False, separators=(',', ':'))
    return win, stars, protocol[:3500], reason
