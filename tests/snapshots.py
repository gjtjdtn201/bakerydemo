"""지킬 기능마다 「화면에서 무엇을 읽어 올지」 정의한 등록부.

테스트(tests/test_features.py)와 기대값 캡처(harness/capture_golden.py)가 같은 등록부를 쓴다.
번호(K1-1 …)는 notes/keep.md의 한 줄과 같다. 함수는 사용자가 보는 값만 돌려준다.
"""
from datetime import datetime, timedelta
from urllib.parse import quote

from django.apps import apps

from .helpers import api, page_of, view

CASES = []

FEATURES = {
    'K1': ('메뉴', 'k1_menu'),
    'K2': ('블로그', 'k2_blog'),
    'K3': ('빵', 'k3_breads'),
    'K4': ('매장', 'k4_locations'),
    'K5': ('검색', 'k5_search'),
    'K6': ('문의', 'k6_contact'),
    'K7': ('외부 연동 API', 'k7_api'),
    'K8': ('데이터', 'k8_data'),
}

NAV = 'nav:Primary site navigation'


def case(cid, key, title, bug=None):
    """등록부에 확인 항목 하나를 더한다. bug = 원본의 버그를 지킨다는 표시(문장)."""
    def deco(fn):
        CASES.append({'id': cid, 'feature': cid.split('-')[0], 'key': key,
                      'title': title, 'bug': bug, 'fn': fn})
        return fn
    return deco


# ------------------------------------------------------------ 데이터에서 주소 얻기

def site_url(url_path):
    """DB의 url_path('/home/blog/')를 사이트 주소('/blog/')로."""
    return '/' + url_path[len('/home/'):] if url_path.startswith('/home/') else url_path


def live_pages():
    Page = apps.get_model('wagtailcore', 'Page')
    rows = Page.objects.live().filter(depth__gte=2).order_by('path')
    return [(p.id, p.title, site_url(p.url_path)) for p in rows]


def urls_of(app, model):
    M = apps.get_model(app, model)
    return [site_url(p.url_path) for p in M.objects.live().order_by('id')]


def query_models():
    for app in ('wagtailsearch', 'wagtailsearchpromotions'):
        try:
            return apps.get_model(app, 'Query'), apps.get_model(app, 'QueryDailyHits')
        except LookupError:
            continue
    raise LookupError('검색어 기록 모델(Query · QueryDailyHits)을 찾지 못했다')


# ================================================================ K1 메뉴

@case('K1-1', 'home_menu', '홈의 위 메뉴: 항목 글 · 링크 · 순서(드롭다운 자식 포함)')
def k1_1(c):
    v = view(c.client, '/', regions=(NAV,))
    return {'status': v['status'], 'menu': v[NAV]}


@case('K1-2', 'menu_same_everywhere', '모든 화면에서 위 메뉴가 홈과 같다')
def k1_2(c):
    home = view(c.client, '/', regions=(NAV,))[NAV]
    targets = ['/', '/about/', '/blog/', '/breads/', '/locations/', '/contact-us/',
               '/gallery/', '/search/?q=bread', '/blog/tags/yeast/']
    targets += urls_of('blog', 'BlogPage')[:1] + urls_of('breads', 'BreadPage')[:1]
    targets += urls_of('locations', 'LocationPage')[:1]
    out = {}
    for url in targets:
        v = view(c.client, url, regions=(NAV,))
        same = v[NAV] == home
        out[url] = {'status': v['status'], 'menu_same_as_home': same}
        if not same:
            out[url]['menu'] = v[NAV]
    return out


@case('K1-3', 'menu_links_open', '위 메뉴 링크와 로고 링크를 열면 열린다(상태 · 제목)')
def k1_3(c):
    home = view(c.client, '/', regions=(NAV,))
    hrefs = ['/'] + [href for _text, href in home[NAV]['links']]
    out = {}
    for href in dict.fromkeys(hrefs):
        v = view(c.client, href, follow=True, regions=())
        out[href] = {'status': v['status'], 'title': v.get('title'), 'redirects': v['redirects']}
    return out


@case('K1-4', 'hamburger', '☰ 단추가 가리키는 대상이 실제 메뉴 영역이다')
def k1_4(c):
    status, page = page_of(c.client, '/')
    out = []
    for b in page['buttons']:
        if b.get('data-toggle') != 'collapse':
            continue
        target = b.get('data-target', '')
        out.append({'label': b.get('aria-label'), 'target': target,
                    'target_exists': target.lstrip('#') in page['ids']})
    return {'status': status, 'buttons': out}


@case('K1-5', 'home_page', '홈 본문의 글과 링크')
def k1_5(c):
    return view(c.client, '/')


# ================================================================ K2 블로그

@case('K2-1', 'list_order', '블로그 목록: 글 순서 · 날짜 · 글쓴이 · 태그 목록')
def k2_1(c):
    return view(c.client, '/blog/')


@case('K2-2', 'tag_pages', '태그마다 그 태그의 글만 남는다(태그 전부)')
def k2_2(c):
    Tag = apps.get_model('taggit', 'Tag')
    return {t.slug: view(c.client, '/blog/tags/%s/' % t.slug) for t in Tag.objects.order_by('id')}


@case('K2-3', 'post_tag_links', '글에 달린 태그 링크와 그 링크를 눌렀을 때 도착한 화면',
      bug='글의 태그 링크가 /로 끝나지 않아 눌러도 한 번 301으로 돌아서 도착한다(blog/models.py get_tags)')
def k2_3(c):
    out = {}
    for url in urls_of('blog', 'BlogPage'):
        v = view(c.client, url)
        tag_links = [[t, h] for t, h in v['main']['links'] if '/tags/' in h]
        landed = {}
        for _t, href in tag_links:
            r = view(c.client, href, follow=True)
            landed[href] = {
                'status': r['status'], 'redirects': r['redirects'],
                'posts': [t for t, h in r['main']['links']
                          if h.startswith('/blog/') and '/tags/' not in h] if r['main'] else None}
        out[url] = {'tag_links': tag_links, 'landed': landed}
    return out


@case('K2-4', 'unknown_tag', '없는 태그 · 태그 없는 주소는 목록으로 돌아가고 안내가 뜬다')
def k2_4(c):
    return {url: view(c.client, url, follow=True)
            for url in ['/blog/tags/nope/', '/blog/tags/', '/blog/tags/yeast']}


@case('K2-5', 'post_pages', '글 화면: 소개 · 날짜 · 글쓴이 · 본문 · 태그')
def k2_5(c):
    return {url: view(c.client, url) for url in urls_of('blog', 'BlogPage')}


# ================================================================ K3 빵

@case('K3-1', 'list', '빵 목록: 최근 공개순, 빵마다 원산지(Origin) · 종류(Type)')
def k3_1(c):
    return view(c.client, '/breads/')


@case('K3-2', 'paging', '쪽 번호가 범위 밖이거나 숫자가 아닐 때(빵 11개는 한 쪽에 다 들어간다)')
def k3_2(c):
    return {q: view(c.client, '/breads/' + q) for q in ['?page=1', '?page=2', '?page=0', '?page=abc', '?page=-1']}


@case('K3-3', 'details', '빵 상세: 원산지 · 종류 · 재료')
def k3_3(c):
    return {url: view(c.client, url) for url in urls_of('breads', 'BreadPage')}


# ================================================================ K4 매장

@case('K4-1', 'index', '매장 목록: 이름순과 링크',
      bug='매장 주소와 이름이 어긋난다(new-york=Hof, london=Vik, wellington=Selfoss)')
def k4_1(c):
    return view(c.client, '/locations/')


@case('K4-2', 'details', '매장 상세: 영업시간 줄 · 주소 · 소개(수요일 10:00으로 고정)')
def k4_2(c):
    return {url: view(c.client, url) for url in urls_of('locations', 'LocationPage')}


_DAY_INDEX = {'MON': 0, 'TUES': 1, 'WED': 2, 'THUR': 3, 'FRI': 4, 'SAT': 5, 'SUN': 6}
_MONDAY = datetime(2022, 4, 11)


def _moments(location):
    """매장의 영업시간 경계(앞 · 같은 · 뒤 1분)와 요일별 정오를 고정할 시각으로."""
    found = set()
    for day in range(7):
        found.add(_MONDAY + timedelta(days=day, hours=12))
    for h in location.hours_of_operation.all():
        base = _MONDAY + timedelta(days=_DAY_INDEX[h.day])
        for t in (h.opening_time, h.closing_time):
            if t:
                for delta in (-1, 0, 1):
                    found.add(datetime.combine(base.date(), t) + timedelta(minutes=delta))
    return sorted(found)


@case('K4-3', 'open_status', '영업 상태 문구(영업 중 / 영업 종료)를 요일 · 경계 시각마다',
      bug='화요일 · 목요일은 영업시간 안이어도 항상 「닫힘」으로 나온다(요일을 TUE · THU로 만들어 TUES · THUR와 비교)')
def k4_3(c):
    M = apps.get_model('locations', 'LocationPage')
    out = {}
    for loc in M.objects.live().order_by('id'):
        url = site_url(loc.url_path)
        states = {}
        for moment in _moments(loc):
            with c.freeze(moment):
                text = (view(c.client, url)['main'] or {}).get('text', '')
            if 'This location is currently open' in text:
                state = 'open'
            elif 'Sorry, this location is currently closed' in text:
                state = 'closed'
            else:
                state = 'unknown'
            states[moment.strftime('%a %H:%M')] = state
        out[url] = states
    return out


# ================================================================ K5 검색

SEARCH_QUERIES = ['bread', 'london', 'chocolate', 'circus', 'baking', 'yeast',
                  'Reykjavik', 'soda', 'ICELANDIC', 'Höfn', 'the']


@case('K5-1', 'results', '검색하면 맞는 글 · 빵 · 매장이 나온다(질의마다 결과와 순서)',
      bug='결과 라벨이 글 「Blog post:」 · 매장 「Location:」인데 빵만 「Bread」(콜론 없음). '
          '「circus」는 「Bread and Circuses」 글이 있어도 결과 없음, 「london」도 결과 없음')
def k5_1(c):
    return {q: view(c.client, '/search/?q=' + quote(q)) for q in SEARCH_QUERIES}


@case('K5-2', 'empty_and_none', '질의가 없거나 비었거나 결과가 없을 때의 문구',
      bug='공백만 넣은 검색(?q=%20%20)은 500 오류(AttributeError)로 끝난다')
def k5_2(c):
    return {q: view(c.client, '/search/' + q)
            for q in ['', '?q=', '?q=zzzzqq', '?q=%20%20', '?q=%25', '?page=2&q=bread']}


@case('K5-3', 'header_form_target', '머리말 검색창이 가는 주소(/search?q=…)로 검색해도 결과가 나온다')
def k5_3(c):
    return {q: view(c.client, '/search?q=' + q, follow=True) for q in ['london', 'bread']}


@case('K5-4', 'query_log', '검색하면 검색어 기록이 남는다(검색어별 누적 횟수)')
def k5_4(c):
    Query, Hits = query_models()
    for q in ['london', 'London ', 'bread', 'bread', 'newterm']:
        view(c.client, '/search/?q=' + quote(q), regions=())
    out = {}
    for q in Query.objects.order_by('query_string'):
        out[q.query_string] = sum(h.hits for h in Hits.objects.filter(query=q))
    return out


# ================================================================ K6 문의

VALID = {'subject': 'Hello', 'your_name': 'Test User', 'your_email': 'test@example.com',
         'purpose': 'Question', 'body': 'Do you sell bread?'}


def _submissions():
    S = apps.get_model('wagtailforms', 'FormSubmission')
    return [s.form_data for s in S.objects.order_by('id')]


def _outbox():
    from django.core import mail
    return [{'subject': m.subject, 'to': list(m.to), 'from': m.from_email,
             'body': m.body} for m in mail.outbox]


@case('K6-1', 'form', '문의 폼 칸: 이름 · 종류 · 필수 · 기본값 · 선택지')
def k6_1(c):
    status, page = page_of(c.client, '/contact-us/')
    return {'status': status, 'title': page['title'],
            'labels': page['labels'],
            'controls': [x for x in page['controls'] if x['name'] != 'q'],  # q = 머리말 검색창
            'main_text': page['regions']['main']['text']}


@case('K6-2', 'submit_ok', '문의를 보내면 감사 화면이 뜨고 저장되고 메일이 간다')
def k6_2(c):
    before = len(_submissions())
    v = view(c.client, '/contact-us/', post=VALID)
    return {'screen': v, 'submissions_before': before, 'submissions_after': len(_submissions()),
            'saved': _submissions()[-1], 'mail': _outbox()}


@case('K6-3', 'submit_empty', '빈 칸으로 보내면 오류가 뜨고 저장되지 않는다',
      bug='칸별 오류 문구는 없고 폼 위에 「This field is required.」 한 줄만 뜬다')
def k6_3(c):
    v = view(c.client, '/contact-us/', post={})
    return {'screen': v, 'submissions_after': len(_submissions()), 'mail': _outbox()}


@case('K6-4', 'submit_invalid', '잘못된 이메일 · 목록에 없는 목적 값 · 한 칸만 채움',
      bug='저장은 되지 않지만 오류 문구가 하나도 뜨지 않고 폼만 다시 보인다(이메일 · 목적 값이 틀려도 마찬가지)')
def k6_4(c):
    out = {}
    for name, change in [('bad_email', {'your_email': 'not-an-email'}),
                         ('bad_purpose', {'purpose': 'Complaint'}),
                         ('blank_except_subject', {'your_name': '', 'your_email': '', 'purpose': '', 'body': ''})]:
        data = dict(VALID, **change)
        v = view(c.client, '/contact-us/', post=data)
        out[name] = {'screen': v, 'submissions_after': len(_submissions()), 'mail': len(_outbox())}
    return out


# ================================================================ K7 외부 연동 API

@case('K7-1', 'pages_list', '/api/v2/pages/ 항목 이름과 값(기본)')
def k7_1(c):
    return api(c.client, '/api/v2/pages/')


@case('K7-2', 'pages_query', 'type · limit · offset · order · child_of · search 조합')
def k7_2(c):
    qs = ['?type=blog.BlogPage', '?type=breads.BreadPage&limit=3&offset=2',
          '?type=locations.LocationPage&order=title', '?order=-first_published_at&limit=5',
          '?child_of=61', '?search=bread', '?type=base.FormPage']
    return {q: api(c.client, '/api/v2/pages/' + q) for q in qs}


@case('K7-3', 'page_detail', '페이지 종류별 상세 /api/v2/pages/<번호>/')
def k7_3(c):
    ids = [60, 62, 34, 64, 69, 70, 76, 61, 3, 63]
    return {str(i): api(c.client, '/api/v2/pages/%d/' % i) for i in ids}


@case('K7-4', 'errors', '없는 번호 · 모르는 필드 · 한도 초과 · 잘못된 type의 오류 응답')
def k7_4(c):
    qs = ['9999/', '?fields=introduction', '?limit=1000', '?type=nope.Nope',
          '?order=nonexistent', '?offset=-1', '?limit=abc']
    return {q: api(c.client, '/api/v2/pages/' + q) for q in qs}


# ================================================================ K8 데이터

@case('K8-1', 'page_tree', '페이지 트리: 경로 · 제목 · 종류 · 공개 · 메뉴 노출 · 처음 공개한 때')
def k8_1(c):
    Page = apps.get_model('wagtailcore', 'Page')
    return [[p.depth, p.url_path, p.title, p.content_type.model, p.live, p.show_in_menus,
             p.first_published_at.isoformat() if p.first_published_at else None]
            for p in Page.objects.order_by('path').select_related('content_type')]


@case('K8-2', 'images', '이미지: 번호 · 제목 · 크기 · 컬렉션 · 파일 이름')
def k8_2(c):
    Image = apps.get_model('wagtailimages', 'Image')
    rows = [[i.id, i.title, i.width, i.height, i.collection.name, i.file.name]
            for i in Image.objects.order_by('id').select_related('collection')]
    return {'count': len(rows), 'rows': rows}


@case('K8-3', 'other_data', '사람 · 태그 · 나라 · 빵 종류 · 재료 · 푸터 · 사이트 · 문의 · 검색 기록')
def k8_3(c):
    g = apps.get_model
    Query, Hits = query_models()
    site = g('wagtailcore', 'Site').objects.select_related('root_page').get()
    return {
        'people': [[p.first_name, p.last_name, p.job_title] for p in g('base', 'People').objects.order_by('id')],
        'footer': [f.body for f in g('base', 'FooterText').objects.order_by('id')],
        'tags': [t.name for t in g('taggit', 'Tag').objects.order_by('id')],
        'countries': [x.title for x in g('breads', 'Country').objects.order_by('id')],
        'bread_types': [x.title for x in g('breads', 'BreadType').objects.order_by('id')],
        'ingredients': [x.name for x in g('breads', 'BreadIngredient').objects.order_by('id')],
        'site': [site.hostname, site.port, site.site_name, site.root_page.title, site.is_default_site],
        'groups': [x.name for x in g('auth', 'Group').objects.order_by('id')],
        'users': g('auth', 'User').objects.count(),
        'form_submissions': _submissions(),
        'search_queries': [[q.query_string, sum(h.hits for h in Hits.objects.filter(query=q))]
                           for q in Query.objects.order_by('id')],
        'collections': [x.name for x in g('wagtailcore', 'Collection').objects.order_by('path')],
    }


@case('K8-4', 'all_pages_open', '공개 페이지가 모두 열린다(상태 · 제목)')
def k8_4(c):
    out = {}
    for pk, title, url in live_pages():
        v = view(c.client, url, regions=())
        out[url] = [pk, title, v['status'], v.get('title')]
    return out
