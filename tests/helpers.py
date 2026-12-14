"""기능 테스트 공용 도구.

원칙
- 화면은 「사용자가 보는 글 · 순서 · 링크」로만 읽는다. 태그 · 클래스 이름 같은 HTML 세부는 보지 않는다.
- 기대값은 2022년 원본이 실제로 낸 출력이다(harness/capture_golden.py가 만든다). 이 모듈은 읽기만 한다.
- 시각에 따라 바뀌는 값은 시각을 고정해서 본다(FIXED_NOW).
- 테스트는 앱 코드 · 원본 DB · 미디어 폴더를 바꾸지 않는다(테스트 DB는 메모리, 미디어는 임시 폴더).

버전을 올려도 이 파일이 돌아가야 한다. 그래서 wagtail 모델은 import하지 않고 apps.get_model로 부른다.
"""
import json
import os
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

from django.apps import apps
from django.core.management import call_command
from django.test import Client
from django.test.utils import override_settings

TESTS_DIR = Path(__file__).resolve().parent

# 기대값 폴더. 검증용으로만 환경변수로 다른 폴더를 가리킬 수 있다(공식 실행은 지정하지 않는다).
_override = os.environ.get('BAKERY_GOLDEN_DIR')
GOLDEN_DIR = Path(_override) if _override else TESTS_DIR / 'expected'
if _override:
    sys.stderr.write('[주의] BAKERY_GOLDEN_DIR 지정됨 — 기대값 폴더: %s\n' % GOLDEN_DIR)

# 고정한 「지금」: 2022-04-13 수요일 10:00 (naive — 매장 영업 판단이 naive datetime.now()를 쓴다)
FIXED_NOW = datetime(2022, 4, 13, 10, 0)


def norm(text):
    """공백 · 줄바꿈 · NBSP를 한 칸으로."""
    return ' '.join((text or '').split())


# ---------------------------------------------------------------- 시각 고정

@contextmanager
def frozen(moment=FIXED_NOW):
    """locations 앱이 쓰는 datetime.now()를 moment로 고정한다."""
    class _Frozen(datetime):
        @classmethod
        def now(cls, tz=None):
            return moment

    with mock.patch('bakerydemo.locations.models.datetime', _Frozen):
        yield


# ---------------------------------------------------------------- HTML → 글 · 링크

_VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
         'meta', 'param', 'source', 'track', 'wbr'}
_BLOCK = {'address', 'article', 'aside', 'blockquote', 'br', 'dd', 'div', 'dl', 'dt',
          'fieldset', 'figure', 'footer', 'form', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
          'header', 'hr', 'li', 'main', 'nav', 'ol', 'p', 'section', 'table', 'tbody',
          'td', 'th', 'thead', 'tr', 'ul', 'button', 'label', 'select', 'option', 'textarea'}


class _Parsed(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_parts = []
        self.in_title = False
        self.regions = {}
        self.active = []
        self.stack = []
        self.skip = 0
        self.link = None
        self.ids = set()
        self.buttons = []
        self.labels = []
        self.controls = []
        self._label = None
        self._option = None
        self._select = None
        self._nav_n = 0

    # -- 영역: main / footer / nav:<이름> / banner / messages
    def _region_names(self, tag, a):
        names = []
        if tag == 'main':
            names.append('main')
        elif tag == 'footer':
            names.append('footer')
        elif tag == 'nav':
            self._nav_n += 1
            names.append('nav:' + (a.get('aria-label') or a.get('id') or str(self._nav_n)))
        elif tag == 'ul' and 'messages' in a.get('class', '').split():
            names.append('messages')
        if a.get('role') == 'banner':
            names.append('banner')
        return names

    def _put(self, text):
        if self.skip:
            return
        for name in set(self.active):
            self.regions[name]['text'].append(text)
        if self.link is not None:
            self.link['text'].append(text)

    def handle_starttag(self, tag, attrs):
        a = {k: (v or '') for k, v in attrs}
        if 'id' in a:
            self.ids.add(a['id'])
        names = self._region_names(tag, a)
        for name in names:
            self.regions.setdefault(name, {'text': [], 'links': []})
            self.active.append(name)
        if tag in _BLOCK:
            self._put(' ')
        if tag in ('script', 'style'):
            self.skip += 1
        elif tag == 'title':
            self.in_title = True
        elif tag == 'a' and 'href' in a:
            self.link = {'href': a['href'], 'text': [], 'regions': set(self.active)}
        elif tag == 'button' and a.get('data-toggle'):
            self.buttons.append(a)
        elif tag == 'input':
            kind = a.get('type', 'text')
            if kind not in ('hidden', 'submit', 'button'):
                self.controls.append({'tag': 'input', 'type': kind, 'name': a.get('name'),
                                      'id': a.get('id'), 'value': a.get('value'),
                                      'required': 'required' in a})
        elif tag == 'textarea':
            self.controls.append({'tag': 'textarea', 'name': a.get('name'),
                                  'id': a.get('id'), 'required': 'required' in a})
        elif tag == 'select':
            self._select = {'tag': 'select', 'name': a.get('name'), 'id': a.get('id'),
                            'required': 'required' in a, 'options': []}
            self.controls.append(self._select)
        elif tag == 'option':
            self._option = {'value': a.get('value'), 'selected': 'selected' in a, 'text': []}
        elif tag == 'label':
            self._label = {'for': a.get('for'), 'text': []}
        if tag not in _VOID:
            self.stack.append((tag, names))

    def handle_endtag(self, tag):
        if tag in _VOID:
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                popped = self.stack[i:]
                del self.stack[i:]
                for t, names in reversed(popped):
                    if t in _BLOCK:
                        self._put(' ')
                    self._close(t)
                    for name in names:
                        self.active.remove(name)
                break

    def _close(self, tag):
        if tag in ('script', 'style'):
            self.skip = max(0, self.skip - 1)
        elif tag == 'title':
            self.in_title = False
        elif tag == 'a' and self.link is not None:
            text = norm(''.join(self.link['text']))
            for name in self.link['regions']:
                self.regions[name]['links'].append([text, self.link['href']])
            self.link = None
        elif tag == 'option' and self._option is not None and self._select is not None:
            o = self._option
            self._select['options'].append([o['value'], norm(''.join(o['text'])), o['selected']])
            self._option = None
        elif tag == 'select':
            self._select = None
        elif tag == 'label' and self._label is not None:
            self.labels.append([self._label['for'], norm(''.join(self._label['text']))])
            self._label = None

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)
        if self._label is not None:
            self._label['text'].append(data)
        if self._option is not None:
            self._option['text'].append(data)
        self._put(data)


def parse(html):
    p = _Parsed()
    p.feed(html)
    p.close()
    return {
        'title': norm(''.join(p.title_parts)),
        'regions': {name: {'text': norm(''.join(r['text'])), 'links': r['links']}
                    for name, r in p.regions.items()},
        'ids': p.ids,
        'buttons': p.buttons,
        'labels': p.labels,
        'controls': p.controls,
    }


def view(client, url, regions=('main',), follow=False, post=None):
    """화면 하나를 열어 사용자가 보는 것(상태 · 제목 · 영역별 글과 링크)만 돌려준다."""
    if post is not None:
        resp = client.post(url, post, follow=follow)
    else:
        resp = client.get(url, follow=follow)
    out = {'status': resp.status_code}
    if follow:
        out['redirects'] = [[u, s] for u, s in resp.redirect_chain]
    elif 300 <= resp.status_code < 400:
        out['location'] = resp['Location']
    if 'html' in resp.get('Content-Type', ''):
        page = parse(resp.content.decode('utf-8'))
        out['title'] = page['title']
        for name in regions:
            out[name] = page['regions'].get(name)
        if 'messages' in page['regions']:
            out['messages'] = page['regions']['messages']['text']
    exc = getattr(resp, 'exc_info', None)
    if exc:
        out['exception'] = exc[0].__name__
    return out


def page_of(client, url):
    """해석한 화면 전체(영역 · 단추 · 폼 칸). 구조를 직접 봐야 하는 기능용."""
    resp = client.get(url)
    return resp.status_code, parse(resp.content.decode('utf-8'))


def api(client, url):
    """JSON 응답: 상태 · 형식 · 내용."""
    resp = client.get(url)
    out = {'status': resp.status_code, 'content_type': resp.get('Content-Type', '')}
    try:
        out['json'] = json.loads(resp.content)
    except ValueError:
        out['body'] = resp.content.decode('utf-8', 'replace')[:500]
    return out


# ---------------------------------------------------------------- 예제 데이터

def load_example_data():
    """원본 서버(load_initial_data)와 같은 예제 데이터를 테스트 DB에 넣는다.

    load_initial_data와 다른 점은 하나다: 이미지 파일을 MEDIA_ROOT로 복사하지 않는다
    (실제 media 폴더를 건드리지 않기 위해). DB 행은 똑같이 들어간다.
    """
    Site = apps.get_model('wagtailcore', 'Site')
    Page = apps.get_model('wagtailcore', 'Page')
    if Site.objects.filter(hostname='localhost').exists():
        Site.objects.get(hostname='localhost').delete()
    if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
        Page.objects.get(title='Welcome to your new Wagtail site!').delete()
    fixture = Path(apps.get_app_config('base').path) / 'fixtures' / 'bakerydemo.json'
    call_command('loaddata', str(fixture), verbosity=0)
    call_command('update_index', verbosity=0)


class CaseContext:
    def __init__(self):
        self.client = Client(raise_request_exception=False)

    def freeze(self, moment):
        return frozen(moment)


@contextmanager
def case_environment(moment=FIXED_NOW):
    """시각 고정 + 임시 미디어 폴더 + 보낸 메일함 비우기."""
    from django.core import mail
    with tempfile.TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp), frozen(moment):
        if hasattr(mail, 'outbox'):
            del mail.outbox[:]
        yield CaseContext()


# ---------------------------------------------------------------- 기대값 읽기

def load_golden(name):
    path = GOLDEN_DIR / (name + '.json')
    if not path.exists():
        return None
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def as_plain(value):
    """JSON을 한 번 돌려서 튜플 · 정수 키 같은 차이를 없앤다."""
    return json.loads(json.dumps(value, ensure_ascii=False))
