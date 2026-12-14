"""기능 테스트가 정말 버그를 잡는지 일부러 깨 본다(뮤테이션 검사).

keep.md의 줄마다 그 결과를 만드는 앱 코드에 버그를 하나 넣고 → 테스트를 돌리고 → git restore로 되돌린다.
한 번에 하나만 넣고, 되돌린 뒤 앱 파일이 깨끗한지 확인하지 못하면 즉시 멈춘다.

사용 (저장소 루트):
    python harness/mutation_check.py --dry          # 버그를 넣을 자리가 한 곳씩인지만 확인(테스트 안 돌림)
    python harness/mutation_check.py <결과.json>    # 실제로 돌린다

기대값 폴더는 BAKERY_GOLDEN_DIR이 있으면 그것을, 없으면 tests/expected를 쓴다(테스트와 같다).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = ROOT / '.venv' / 'Scripts' / 'python.exe'
APP = ['bakerydemo', 'manage.py']

NAV = 'bakerydemo/base/templatetags/navigation_tags.py'
HEADER = 'bakerydemo/templates/includes/header.html'
BLOG = 'bakerydemo/blog/models.py'
BREADS = 'bakerydemo/breads/models.py'
LOC = 'bakerydemo/locations/models.py'
SEARCH = 'bakerydemo/search/views.py'
BASE = 'bakerydemo/base/models.py'
API = 'bakerydemo/api.py'
SETTINGS = 'bakerydemo/settings/base.py'
FIXTURE = 'bakerydemo/base/fixtures/bakerydemo.json'

GET_FORM_ANCHOR = "    thank_you_text = RichTextField(blank=True)\n"


def get_form(body):
    return GET_FORM_ANCHOR + (
        "\n    def get_form(self, *args, **kwargs):\n"
        "        form = super().get_form(*args, **kwargs)\n" + body + "        return form\n")


def fixture(fn):
    def apply(text):
        data = json.loads(text)
        fn(data)
        return json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    return apply


def _obj(data, model, pk):
    return next(o for o in data if o['model'] == model and o['pk'] == pk)


# (번호, 줄 설명, 파일, 바꿀 글(old) 또는 함수, 새 글(new), 어떤 버그인가)
M = [
    ('K1-1', NAV, "    menuitems = parent.get_children().live().in_menu()\n",
     "    menuitems = parent.get_children().live().in_menu().order_by('-path')\n",
     '위 메뉴 순서를 거꾸로'),
    ('K1-2', NAV, "        'calling_page': calling_page,\n        'menuitems': menuitems,\n",
     "        'calling_page': calling_page,\n        'menuitems': (menuitems[1:] if calling_page and calling_page.depth > 3 else menuitems),\n",
     '깊은 화면(글 · 빵 · 매장 상세)에서만 메뉴 첫 항목이 빠진다'),
    ('K1-3', 'bakerydemo/templates/tags/top_menu.html', '<a href="{% pageurl menuitem %}" role="menuitem">',
     '<a href="{% pageurl menuitem %}missing/" role="menuitem">', '메뉴 링크가 없는 주소를 가리킨다'),
    ('K1-4', HEADER, 'data-target="#main-navigation"', 'data-target="#main-nav"', '☰ 단추가 없는 자리를 가리킨다'),
    ('K1-5', 'bakerydemo/templates/base/home_page.html', 'page.featured_section_1.specific.children|slice:"4"',
     'page.featured_section_1.specific.children|slice:"3"', '홈 추천 구역에서 빵이 4개 → 3개'),
    ('K2-1', BLOG, "            '-date_published')", "            'date_published')", '블로그 목록 순서를 거꾸로'),
    ('K2-2', BLOG, "            posts = posts.filter(tags=tag)", "            posts = posts", '태그를 눌러도 글이 걸러지지 않는다'),
    ('K2-3', BLOG, "                'tags',\n                tag.slug", "                'tag',\n                tag.slug",
     '글의 태그 링크 주소를 틀리게'),
    ('K2-4', BLOG, "'There are no blog posts tagged with \"{}\"'", "'No posts for \"{}\"'", '없는 태그 안내 문구를 바꾼다'),
    ('K2-5', 'bakerydemo/templates/blog/blog_page.html', "{% if page.date_published %}", "{% if False %}",
     '글 화면에서 날짜가 사라진다'),
    ('K3-1', BREADS, "order_by('-first_published_at')", "order_by('first_published_at')", '빵 목록 순서를 거꾸로'),
    ('K3-2', BREADS, "Paginator(self.get_breads(), 12)", "Paginator(self.get_breads(), 10)", '한 쪽 12개 → 10개'),
    ('K3-3', 'bakerydemo/templates/breads/bread_page.html', "{% if page.origin %}", "{% if False %}",
     '빵 상세에서 원산지가 사라진다'),
    ('K4-1', LOC, "            'title')", "            '-title')", '매장 목록을 이름 거꾸로'),
    ('K4-2', 'bakerydemo/templates/locations/location_page.html', "{{ hours.opening_time }}", "{{ hours.closing_time }}",
     '영업시간에 여는 시각 대신 닫는 시각이 두 번 나온다'),
    ('K4-3', LOC, "closing_time__gte=current_time", "closing_time__gt=current_time", '닫는 시각 정각에 「닫힘」으로 바뀐다(경계 한 칸)'),
    ('K4-3+', LOC, "        current_day = now.strftime('%a').upper()\n",
     "        current_day = now.strftime('%a').upper()\n        current_day = {'TUE': 'TUES', 'THU': 'THUR'}.get(current_day, current_day)\n",
     '[원본 버그를 고쳐 본다] 화 · 목도 영업 중으로 나오게'),
    ('K5-1', SEARCH, "bread_results = BreadPage.objects.live().search(search_query)",
     "bread_results = BreadPage.objects.live().none()", '검색 결과에서 빵이 빠진다'),
    ('K5-1+', 'bakerydemo/templates/search/search_results.html', "                                    Bread\n",
     "                                    Bread:\n", '[원본 버그를 고쳐 본다] 빵 라벨에 콜론을 붙인다'),
    ('K5-2', 'bakerydemo/templates/search/search_results.html', "No results found", "Nothing found", '결과 없음 문구를 바꾼다'),
    ('K5-2+', SEARCH, "search_query = request.GET.get('q', None)",
     "search_query = (request.GET.get('q', None) or '').strip() or None",
     '[원본 버그를 고쳐 본다] 공백만 넣은 검색을 질의 없음으로 처리'),
    ('K5-3', HEADER, 'action="/search"', 'action="/search/missing"', '머리말 검색창이 없는 주소로 보낸다'),
    ('K5-4', SEARCH, "        query.add_hit()", "        pass", '검색해도 검색어 기록이 남지 않는다'),
    ('K6-1', BASE, GET_FORM_ANCHOR, get_form("        form.fields['subject'].label = 'Title'\n"),
     '문의 폼의 「Subject」 칸 이름이 「Title」로'),
    ('K6-2', 'bakerydemo/templates/base/form_page_landing.html', "{{ page.thank_you_text|richtext }}",
     "{{ page.thank_you_text|richtext|truncatechars:12 }}", '감사 화면 문구가 잘린다'),
    ('K6-3', BASE, GET_FORM_ANCHOR,
     get_form("        for f in form.fields.values():\n            f.required = False\n"),
     '빈 칸으로 보내도 통과해 저장된다'),
    ('K6-4', BASE, GET_FORM_ANCHOR,
     get_form("        from django import forms\n        form.fields['your_email'] = forms.CharField(required=True)\n"
              "        form.fields['purpose'] = forms.CharField(required=True)\n"),
     '이메일 · 목적 값을 검사하지 않고 통과시킨다'),
    ('K7-1', API, "api_router.register_endpoint('pages', PagesAPIViewSet)\n",
     "class _Pages(PagesAPIViewSet):\n    listing_default_fields = PagesAPIViewSet.listing_default_fields + ['seo_title']\n\n\n"
     "api_router.register_endpoint('pages', _Pages)\n", '목록 응답에 항목 하나가 더 나온다'),
    ('K7-2', API, "api_router.register_endpoint('pages', PagesAPIViewSet)\n",
     "class _Pages(PagesAPIViewSet):\n    def get_queryset(self):\n        return super().get_queryset().exclude(slug='bagel')\n\n\n"
     "api_router.register_endpoint('pages', _Pages)\n", '목록에서 빵 하나(bagel)가 빠진다'),
    ('K7-3', API, "api_router.register_endpoint('pages', PagesAPIViewSet)\n",
     "class _Pages(PagesAPIViewSet):\n    meta_fields = [f for f in PagesAPIViewSet.meta_fields if f != 'seo_title']\n\n\n"
     "api_router.register_endpoint('pages', _Pages)\n", '상세 응답에서 seo_title 항목이 빠진다'),
    ('K7-4', SETTINGS, 'WAGTAIL_SITE_NAME = "bakerydemo"\n', 'WAGTAIL_SITE_NAME = "bakerydemo"\nWAGTAILAPI_LIMIT_MAX = 50\n',
     'API 한도 초과 오류 문구의 한도 값이 바뀐다(20 → 50)'),
    ('K8-1', FIXTURE, None,
     fixture(lambda d: _obj(d, 'wagtailcore.page', 76)['fields'].update(first_published_at='2020-01-01T00:00:00Z')),
     '예제 데이터: 「About」 페이지의 처음 공개 시각이 바뀐다'),
    ('K8-2', FIXTURE, None,
     fixture(lambda d: _obj(d, 'wagtailimages.image', 9)['fields'].update(width=1081)),
     '예제 데이터: 이미지 하나의 너비가 1080 → 1081'),
    ('K8-3', FIXTURE, None,
     fixture(lambda d: next(o for o in d if o['model'] == 'base.people' and o['pk'] == 4)['fields'].update(job_title='Intern')),
     '예제 데이터: 사람 한 명의 직함이 바뀐다'),
    ('K8-4', FIXTURE, None,
     fixture(lambda d: _obj(d, 'wagtailcore.page', 39)['fields'].update(live=False)),
     '예제 데이터: 빵 「Bagel」 페이지가 비공개가 된다'),
]


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')


def app_clean():
    return git('status', '--porcelain', '--', *APP).stdout.strip() == ''


def apply(path, old, new):
    p = ROOT / path
    text = p.read_bytes().decode('utf-8')
    if callable(new):
        out = new(text)
    else:
        if text.count(old) != 1:
            raise ValueError('바꿀 글이 %d곳(1곳이어야 한다): %s' % (text.count(old), path))
        out = text.replace(old, new)
    p.write_bytes(out.encode('utf-8'))


def run_tests():
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    r = subprocess.run([str(PY), 'manage.py', 'test'], cwd=ROOT, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', env=env)
    out = r.stdout + r.stderr
    failed = re.findall(r'^(?:FAIL|ERROR): (test_\w+|\S+) \(([^)]*)\)', out, re.M)
    ran = re.search(r'^Ran (\d+) tests?', out, re.M)
    return {'ran': int(ran.group(1)) if ran else 0, 'failed': failed, 'returncode': r.returncode,
            'tail': out[-1500:]}


def ids_of(failed):
    ids = []
    for name, _cls in failed:
        m = re.match(r'test_k(\d)_(\d)_', name)
        ids.append('K%s-%s' % m.groups() if m else name)
    return ids


def main():
    dry = len(sys.argv) > 1 and sys.argv[1] == '--dry'
    out_path = None if dry else (sys.argv[1] if len(sys.argv) > 1 else None)
    if not app_clean():
        sys.exit('앱 파일이 깨끗하지 않다. 먼저 정리해야 시작한다:\n' + git('status', '--short', '--', *APP).stdout)
    results = []
    only = os.environ.get('MUTATION_ONLY', '').split(',')
    for cid, path, old, new, desc in M:
        if only != [''] and cid not in only:
            continue
        target = cid.rstrip('+')
        rec = {'id': cid, 'target': target, 'file': path, 'bug': desc}
        try:
            apply(path, old, new)
            if dry:
                rec['status'] = '자리 확인됨'
            else:
                res = run_tests()
                ids = ids_of(res['failed'])
                rec.update(ran=res['ran'], failed=ids, returncode=res['returncode'])
                if res['ran'] < 32 or any(not i.startswith('K') for i in ids):
                    rec['broken'] = res['tail']
        except ValueError as e:
            rec['status'] = '건너뜀: %s' % e
        finally:
            r = git('restore', '--', path)
            rec['restored'] = (r.returncode == 0) and app_clean()
        results.append(rec)
        print('%-6s %s -> %s' % (cid, desc, rec.get('failed', rec.get('status'))), flush=True)
        if not rec['restored']:
            print('되돌리기 실패 — 멈춘다:', r.stderr, git('status', '--short').stdout)
            break
    if out_path:
        Path(out_path).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    print('앱 파일 깨끗함:', app_clean())


if __name__ == '__main__':
    main()
