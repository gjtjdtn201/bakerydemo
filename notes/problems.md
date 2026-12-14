# 문제 기록 (초안) — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드

작성일: 2026-12-14. 초안이다. 무엇을 채택할지는 각 문제의 `채택` 칸에 직접 표시한다.
코드는 고치지 않았고, 이 파일이 유일한 산출물이다.

## 기준과 읽는 법

- **참고한 파일**: `notes/request.md`, `notes/gap.md`. `notes/keep.md`는 **없어서** 읽지 못했다. 체크리스트 기준은 `request.md`의 "유지할 기능" 8개(메뉴, 블로그, 빵, 매장, 검색, 문의, 외부 연동 API, 데이터)로 삼았다. `keep.md`를 만들면 「올리지 않은 줄」을 다시 판단해야 할 수 있다.
- **문제로 올린 줄**: `gap.md`에서 (a) 올리기를 막는 줄 전부(1번 표 11줄), (b) 위 8개 기능을 깨뜨릴 수 있는 줄이다.
- **근거 표기**: [코드] 이 저장소 파일, [PyPI] 패키지 메타데이터, [wheel] Wagtail 8.1 배포 파일 내용, [릴리스 노트] Wagtail·Django 공식 노트, [실측] 로컬 DB에서 읽은 값. **⚠ 추정**은 실행해 확인하지 못한 것이다.
- **확인 방법**에 나오는 명령은 제가 실행해 보지 않았다. 업그레이드 **전**에 지금 환경에서 먼저 돌려 기준 값을 저장하고, **후**에 같은 명령을 돌려 비교한다(맨 아래 「확인 스크립트」).
- **얽힘**이 적힌 문제는 혼자 풀어도 확인이 끝나지 않는다. 같이 묶어서 풀어야 한다.

## 문제 한눈에 보기

| ID | 문제 | 종류 | 얽힘 묶음 |
|---|---|---|---|
| P1 | Python이 3.10/3.9에 묶여 있음 | 막음 | 의존성 |
| P2 | 의존성 핀이 8.1·Django 6과 충돌 | 막음 | 의존성 |
| P3 | 앱 코드의 `wagtail.core` import | 막음 | 코드 경로 |
| P4 | 제거된 패널 클래스와 `edit_handlers` | 막음 | 코드 경로 |
| P5 | `modeladmin` 제거 | 막음 | 코드 경로, 의존성 |
| P6 | `Query` 모델 이동 | 막음 | 코드 경로, 검색 |
| P7 | 옛 마이그레이션의 `wagtail.core` import | 막음 | 데이터 이전 |
| P8 | StreamField 칼럼 TEXT → JSON | 막음 | 데이터 이전 |
| P9 | 기존 DB 데이터가 보존되는지 | 깨질 수 있음(데이터) | 데이터 이전 |
| P10 | `wagtailfontawesome` | 막음 | 의존성 |
| P11 | 운영용 Elasticsearch 설정 | 막음(ES를 쓸 때만) | 검색 |
| P12 | 초기 데이터 로드(`load_initial_data`) | 막음(새 환경만) | 데이터 이전, 코드 경로 |
| P13 | 전 화면 기동과 유지 기능 종합 | 깨질 수 있음(전체) | P1~P10 전부 |
| P14 | 검색 결과가 같은지 | 깨질 수 있음(검색) | 검색 |
| P15 | 외부 연동 API 응답이 같은지 | 깨질 수 있음(API) | — |
| P16 | 미디어 저장소 설정이 조용히 무시됨 | 깨질 수 있음(데이터의 이미지) | — |

**얽힘 묶음**

- **의존성**: P1, P2, P5, P10. Python을 3.12로 올려야 Django 6이 깔리고, 핀을 풀어야 8.1이 깔리며, 아이콘·modeladmin 패키지는 교체품을 같이 설치해야 한다.
- **코드 경로**: P3, P4, P5, P6, P12. 모두 같은 `manage.py check` 하나로 확인된다. 하나라도 남으면 나머지의 완료를 확인할 수 없다.
- **데이터 이전**: P7, P8, P9, P12. 마이그레이션이 돌아야(P7) 칼럼이 JSON이 되고(P8), 그 결과 데이터가 같은지(P9) 볼 수 있으며, 빈 DB 로드(P12)도 같은 마이그레이션에 기댄다.
- **검색**: P6, P11, P14.

---

## P1. Python이 3.10/3.9에 묶여 있음
- [ ] 채택
- **종류**: 올리기를 막음 (`gap.md` 1번 표 #1)
- **근거**
  - [코드] `runtime.txt:1` `python-3.10.2`, `Dockerfile:1` `python:3.9-slim`, `Dockerfile:33` `python3.9 -m venv /venv`
  - [실측] `.venv`의 Python은 3.10.22
  - [PyPI] Wagtail 8.1은 Python 3.11 이상. [릴리스 노트] Django 6.0은 3.12 미만 지원을 끊었다.
  - 이 PC의 시스템 Python은 3.12.1이라 가상환경은 새로 만들 수 있다.
- **완료 상태**: 개발용 가상환경, 배포 설정(`runtime.txt`, `Dockerfile`)이 모두 Python 3.12.x를 가리키고, 3.12 환경에서 `pip install`이 끝난다.
- **직접 확인**
  1. `.venv\Scripts\python.exe --version`이 `3.12.x`.
  2. `git grep -nE "python.?3\.(9|10)" -- runtime.txt Dockerfile`이 0건.
- **얽힘**: P2와 같이 풀어야 한다(3.12 환경에서 핀을 풀어야 설치가 끝난다).

## P2. 의존성 핀이 Wagtail 8.1·Django 6과 충돌
- [ ] 채택
- **종류**: 올리기를 막음 (`gap.md` 1번 표 #2, 3번 표의 "디버그 툴바", "오래된 운영 패키지 핀"을 포함)
- **근거**
  - [코드] `requirements/base.txt:1` `Django>=4.0,<4.1`, `:3` `wagtail>=2.16,<2.17`, `:4` `wagtailfontawesome>=1.1.3,<1.2`, `:5` `django-debug-toolbar>=3.2,<4`
  - [코드] 운영용 `requirements/production.txt:2,4,7,8,9,10,12,14`: `elasticsearch==5.5.3`, `dj-database-url==0.4.1`, `whitenoise<5.1`, `boto3==1.9.189`, `google-cloud-storage==1.20.0`, `django-storages<1.9`, `botocore<1.13`, `django-redis==5.2.0`
  - [PyPI] Wagtail 8.1은 Django 5.2 이상과 `modelsearch`, `django-tasks`, `django-ninja` 등 새 의존성을 요구한다.
  - [코드] 디버그 툴바는 운영에서도 항상 로드된다(`settings/base.py:66,78`, `urls.py:5,20`). 그래서 툴바 버전도 같이 올려야 한다. [PyPI] 9.0.0이 Django 5.2~6.1을 지원한다.
  - ⚠ 추정: 옛 운영 패키지 핀(2019년판)이 Python 3.12에서 설치·동작하는지는 확인하지 못했다.
- **완료 상태**: 새 Python 3.12 가상환경에서 개발용(`requirements.txt`)과 운영용(`requirements/production.txt`) 설치가 모두 충돌 없이 끝나고, 설치된 판이 Wagtail 8.1.x·Django 6.x다.
- **직접 확인**
  1. 새 가상환경에서 `pip install -r requirements.txt`가 성공한다. 운영용은 `pip install -r requirements/production.txt`(Windows에서는 `uwsgi` 때문에 실패할 수 있으니 리눅스나 Docker에서 확인).
  2. `pip check`가 "No broken requirements found".
  3. `pip list`에서 Wagtail 8.1.x, Django 6.x가 보인다.
- **얽힘**: P1, P5, P10과 같이 풀어야 한다(설치할 패키지가 서로 정해 주는 관계).

## P3. 앱 코드의 `wagtail.core` import
- [ ] 채택
- **종류**: 올리기를 막음 (`gap.md` #3, 마이그레이션 36줄은 P7로 분리)
- **근거**
  - [코드] `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `base/management/commands/load_initial_data.py:8`, `urls.py:9`, 앱 등록 `settings/base.py:60`
  - [wheel] Wagtail 8.1에 `wagtail/core/`가 없다(5.0에서 제거).
- **완료 상태**: 마이그레이션을 뺀 앱 코드·설정·URL에 `wagtail.core`가 하나도 없다.
- **직접 확인**
  1. `git grep -nE "wagtail\.core" -- "*.py" "*.html" ":(exclude)*/migrations/*"`이 0건.
  2. `python manage.py check`가 통과한다(P4·P5·P6도 풀려야 한다).
- **얽힘**: 코드 경로 묶음(P4, P5, P6, P12). `manage.py check` 하나로 같이 확인된다.

## P4. 제거된 패널 클래스와 `edit_handlers`
- [ ] 채택
- **종류**: 올리기를 막음 (`gap.md` #4)
- **근거**
  - [코드] `base/models.py:8-19`(`StreamFieldPanel`, `ImageChooserPanel`, `PageChooserPanel` import), `blog/models.py:13,16,18`(`SnippetChooserPanel` 포함, 사용은 `:38`), `breads/models.py:7-9,14`, `locations/models.py:10,13`
  - [wheel] `wagtail/admin/edit_handlers`, `wagtail/snippets/edit_handlers`가 없다. `wagtail/images/edit_handlers.py`는 이미지 비교용 클래스만 남았다.
  - [릴리스 노트] 5.0에서 `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel` 등이 제거되었다.
- **완료 상태**: 모든 모델이 새 위치의 패널(`wagtail.admin.panels` 등)을 쓰고, 옛 모듈·클래스 이름이 코드에 없다.
- **직접 확인**
  1. `git grep -nE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" -- "*.py"`가 마이그레이션 밖에서 0건.
  2. `python manage.py check`가 통과한다.
- **얽힘**: 코드 경로 묶음.

## P5. `modeladmin` 제거
- [ ] 채택
- **종류**: 올리기를 막음 (`gap.md` #5)
- **근거**
  - [코드] `base/wagtail_hooks.py:1-2`(import), `:71-72`(등록), `settings/base.py:57`(앱 등록)
  - [릴리스 노트] 6.0에서 `wagtail.contrib.modeladmin`이 제거되었다. [PyPI] 외부 패키지 `wagtail-modeladmin 2.5.0`이 Wagtail 7.0 이상, Django 6.1을 지원한다.
  - 이 코드는 `/admin/`(범위 밖)의 메뉴 구성이지만, 앱이 시작될 때 `wagtail_hooks.py`가 읽히므로 서버 기동을 막는다.
- **완료 상태**: `wagtail.contrib.modeladmin`을 쓰지 않거나 외부 패키지로 대체했고, 서버가 기동한다.
- **직접 확인**
  1. `git grep -n "contrib.modeladmin" -- "*.py"`가 0건(대체 패키지를 쓰면 그 패키지 이름만 남는다).
  2. `python manage.py check`가 통과한다.
- **얽힘**: 코드 경로 묶음, 의존성 묶음(대체 패키지 설치는 P2).

## P6. `Query` 모델 이동
- [ ] 채택
- **종류**: 올리기를 막음 (`gap.md` #6)
- **근거**
  - [코드] `search/views.py:6` `from wagtail.search.models import Query`, 사용은 `:38-41`
  - [wheel] `wagtail/search/models.py`에는 `IndexEntry`뿐이다. `Query`는 `wagtail/contrib/search_promotions/models.py`에 있고 `Query.get`, `add_hit`도 있다. 이 앱은 이미 `settings/base.py:44`에 설치되어 있다.
- **완료 상태**: 검색 화면이 새 위치의 `Query`를 쓰고, 검색할 때마다 검색어가 기록된다.
- **직접 확인**
  1. `python manage.py shell -c "from wagtail.contrib.search_promotions.models import Query"`가 에러 없이 끝난다.
  2. `git grep -n "wagtail.search.models import Query"`가 0건.
  3. `/search/?q=bread`를 한 번 연 뒤 `manage.py shell -c "from wagtail.contrib.search_promotions.models import Query; print(Query.objects.filter(query_string__iexact='bread').exists())"`가 `True`.
- **얽힘**: 코드 경로 묶음. 검색 결과 동일성(P14)과 같이 본다.

## P7. 옛 마이그레이션의 `wagtail.core` import
- [ ] 채택
- **종류**: 올리기를 막음 (`gap.md` #7)
- **근거**
  - [코드] `base` 0001·0002, `blog` 0001·0003, `breads` 0001·0003, `locations` 0001·0003의 36줄(예: `base/migrations/0001_initial.py:7-8`이 `wagtail.core.blocks`, `wagtail.core.fields`를 import)
  - Django는 `migrate`뿐 아니라 거의 모든 `manage.py` 명령에서 마이그레이션 파일을 읽는다. 이 줄이 남아 있으면 8.1에서 import 단계에서 실패한다.
- **완료 상태**: 모든 마이그레이션 파일이 8.1에서 import되고, DB 복사본에서 `migrate`가 끝까지 성공한다.
- **직접 확인**
  1. `git grep -nE "wagtail\.core" -- "*/migrations/*"`가 0건.
  2. **DB 복사본**(`copy bakerydemodb bakerydemodb.before`)으로 `python manage.py migrate`가 성공한다.
  3. `python manage.py makemigrations --check --dry-run`이 "No changes detected".
- **얽힘**: 데이터 이전 묶음(P8, P9, P12)과 같이 풀어야 한다.

## P8. StreamField 칼럼이 TEXT에서 JSON으로 바뀌어야 함
- [ ] 채택
- **종류**: 올리기를 막음 (`gap.md` #8)
- **근거**
  - [코드] StreamField 7개: `base/models.py:124`, `:174`, `:306`, `:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`
  - [실측] 로컬 DB의 `blog_blogpage.body`가 TEXT이고 값이 JSON 문자열(`[{"type": "paragraph_block", ...`)이다.
  - [릴리스 노트] 3.0은 "StreamField를 JSON 기반으로 바꾸는 새 마이그레이션을 만들어 실행하라"고 안내했고, 6.0은 "5.0이 옛 TEXT 기반을 이전하도록 요구했다"고 적었다. 8.1의 `StreamField`는 `use_json_field`를 무시하고 항상 JSON이다([wheel] `wagtail/fields.py`).
- **완료 상태**: 7개 필드의 칼럼이 JSON으로 바뀌었고, 새 마이그레이션이 저장소에 들어갔으며, 본문 내용이 바뀌기 전과 같다.
- **직접 확인**
  1. 복사본 DB에서 `select sql from sqlite_master where name='blog_blogpage'`의 `body` 정의에 `JSON_VALID("body")`가 들어 있다(SQLite의 JSON 칼럼 표시. TEXT만 있으면 아직 안 바뀐 것이다).
  2. `makemigrations --check --dry-run`이 "No changes detected".
  3. 확인 스크립트 ①로 블로그 글, 빵, 매장 상세가 업그레이드 전처럼 200이고, 브라우저로 글 하나의 본문(문단·이미지·인용)이 같게 보인다.
- **얽힘**: 데이터 이전 묶음. P7이 먼저 풀려야 시험할 수 있고, 완료 판단은 P9와 함께 한다.

## P9. 기존 DB의 페이지와 이미지가 그대로 남는지
- [ ] 채택
- **종류**: 유지 기능 "데이터"를 깨뜨릴 수 있음 (`gap.md` 2번 표 "데이터")
- **근거**
  - [실측] 로컬 DB는 `wagtailcore` 마이그레이션 0066까지 적용된 2.16 상태이고, 페이지 31, 이미지 37, 폼 제출 1, 태그 13, 컬렉션 4, 검색 기록 3, 로케일 1이다. `pagerevision`은 0행.
  - [릴리스 노트] 2.16 → 8.1 사이에 `PageRevision` → `Revision` 교체(4.0), `content_json` → `content` JSON 변환(3.0)이 있다. 이 구간을 한 번에 건너뛰어도 되는지 확인하지 못했다(⚠ 추정).
- **완료 상태**: 복사본 DB를 8.1로 마이그레이션한 뒤 페이지 31개·이미지 37개가 같은 제목·경로로 남고, 이미지 파일이 열린다.
- **직접 확인**: 확인 스크립트 ③의 결과(전/후)에서 `pages 31 images 37`이 같고, 목록 `diff`에 차이가 없으며, 이미지 줄의 마지막 값이 모두 `True`.
- **얽힘**: 데이터 이전 묶음(P7, P8, P12).

## P10. `wagtailfontawesome`
- [ ] 채택
- **종류**: 올리기를 막음 (`gap.md` #9)
- **근거**
  - [코드] 앱 등록 `settings/base.py:65`, 템플릿 태그 `templates/includes/head.html:30-31`(모든 화면이 쓰는 헤더)
  - [wheel] `wagtailfontawesome 1.2.1`의 `wagtail_hooks.py`가 `wagtail.core.hooks`와 `pkg_resources`를 import한다. ⚠ 추정: 8.1에서 시작 때 ImportError가 난다(실행해 보지는 않았다). `requirements/base.txt:4`의 핀(`<1.2`)은 더 옛 판이다.
  - 프런트에서는 푸터 SNS 아이콘, 브레드크럼의 집 모양 아이콘이 이 글꼴에 기댄다(`templates/includes/footer.html:8-30`, `templates/tags/breadcrumbs.html:11`).
- **완료 상태**: 이 패키지 없이도, 또는 호환되는 대체로 서버가 기동하고, 화면의 아이콘이 이전처럼 보인다.
- **직접 확인**
  1. `python manage.py check`가 통과하고 `runserver`가 시작된다.
  2. 브라우저에서 홈(`/`)의 푸터 아이콘 3개와 브레드크럼의 집 아이콘이 네모 칸이 아니라 그림으로 보인다.
- **얽힘**: 의존성 묶음(대체 패키지 선택은 P2). 전 화면에 영향을 주므로 P13의 완료 조건이다.

## P11. 운영용 Elasticsearch 설정 (ES를 쓸 때만)
- [ ] 채택
- **종류**: 올리기를 막음 (`gap.md` #10)
- **근거**
  - [코드] `settings/production.py:51`(`from elasticsearch import RequestsHttpConnection`), `:54`(백엔드 `wagtail.search.backends.elasticsearch5`), `requirements/production.txt:2`(`elasticsearch==5.5.3`), `settings/base.py:182`(`'INDEX'` 옵션)
  - [릴리스 노트] ES 5/6 백엔드는 6.0에서 제거됐고, `INDEX` 옵션은 8.0에서 `INDEX_PREFIX`로 바뀌었다(ES·OpenSearch 한정, 다른 백엔드는 옵션이 무시된다).
  - ⚠ 추정: `RequestsHttpConnection`은 새 `elasticsearch` 클라이언트에 없다(확인하지 못함).
  - `ELASTICSEARCH_ENDPOINT` 환경변수를 설정할 때만 걸린다(`production.py:48-50`).
- **완료 상태**: ES를 계속 쓰면 8.1 호환 설정으로 `production` 설정이 로드되고, 안 쓰기로 하면 ES 분기를 정리해 기본(`database`) 검색이 유지된다. 둘 중 무엇인지는 **정해야 한다.**
- **직접 확인**
  1. ES를 쓰는 경우: `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production`과 `ELASTICSEARCH_ENDPOINT=x`를 지정하고 `python manage.py check`가 통과한다.
  2. 안 쓰는 경우: `python manage.py shell -c "from django.conf import settings; print(settings.WAGTAILSEARCH_BACKENDS)"`가 `database` 백엔드다.
- **얽힘**: 검색 묶음(P6, P14). ES를 쓸지 정하는 것이 선행 결정이다.

## P12. 초기 데이터 로드(`load_initial_data`)
- [ ] 채택
- **종류**: 올리기를 막음 — 새 환경(빈 DB)을 만들 때만 (`gap.md` #11)
- **근거**
  - [코드] `base/management/commands/load_initial_data.py:41`이 `base/fixtures/bakerydemo.json`을 `loaddata`로 읽는다.
  - [코드] 그 fixture에 `wagtailsearch.query` 3건, `wagtailsearch.querydailyhits` 3건이 있고, `wagtailcore.grouppagepermission`이 옛 필드 `permission_type`을 쓴다.
  - [wheel] 8.1에서 검색 두 모델은 `wagtailsearchpromotions` 앱으로 이동했고, `GroupPagePermission`은 `permission` 외래키를 쓴다. ⚠ 추정: 이 fixture는 8.1에서 `loaddata`에 실패한다.
  - 기존 DB를 이전하는 경우에는 해당하지 않는다.
- **완료 상태**: 빈 DB에서 `migrate` → `load_initial_data`가 끝까지 성공하고, 데이터 개수가 현재 DB와 같다.
- **직접 확인**: 빈 DB로 `python manage.py migrate && python manage.py load_initial_data`가 에러 없이 끝나고, 확인 스크립트 ③이 `pages 31 images 37`을 낸다.
- **얽힘**: 데이터 이전 묶음(P7, P8에 기댐), 코드 경로 묶음(`load_initial_data.py:8`의 `wagtail.core`는 P3).

## P13. 전 화면 기동과 유지 기능 종합
- [ ] 채택
- **종류**: 유지 기능 8개 전체가 깨질 수 있음 (`gap.md` 2번 표 "전 화면 공통")
- **근거**: [코드] 모든 화면이 같은 헤더·푸터(`templates/base.html`, `templates/includes/head.html:30-31`)를 쓰므로 P3, P4, P7, P10 중 하나라도 남으면 전부 실패한다. 이 문제는 원인이 아니라 **종합 증상**이다.
- **완료 상태**: P1~P10이 풀린 뒤, 업그레이드 전과 비교해 모든 공개 페이지가 같은 상태 코드이고, `request.md`의 유지 기능 8개가 화면에서 그대로 동작한다.
- **직접 확인**
  1. 확인 스크립트 ①의 전/후 `diff`에 차이가 없다(모두 200).
  2. 브라우저로 `request.md`의 항목을 하나씩 본다.
     - 메뉴: 상단 메뉴(Breads, Locations, Blog, Gallery, Contact Us, About)로 각 화면에 가고, 창을 좁히면 ☰ 단추로 메뉴가 열린다.
     - 블로그: 목록 순서가 전과 같고, 태그를 누르면 그 태그의 글만 남는다.
     - 빵: 빵마다 원산지와 종류가 보인다.
     - 매장: 영업시간과 "currently open/closed" 문구가 보인다.
     - 검색: 검색하면 맞는 글·빵·매장이 나온다(P14).
     - 문의: 문의를 보내면 감사 화면이 뜬다.
- **얽힘**: P1~P10 전부와 묶인다. 가장 마지막에 닫는다.

## P14. 검색 결과가 같은지
- [ ] 채택
- **종류**: 유지 기능 "검색"을 깨뜨릴 수 있음 (`gap.md` 2번 표 "검색", 위험 중간~높음)
- **근거**
  - [코드] `search/views.py:20-36`은 `Page.objects.live().search(...)`로 블로그·빵·매장을 각각 검색해 합친다. 색인 설정은 각 모델의 `search_fields`다(`blog/models.py`, `breads/models.py`, `locations/models.py`).
  - [wheel] 8.1은 검색이 `modelsearch`라는 새 의존성에 기댄다(`wagtail/search/models.py`에는 `IndexEntry`뿐). ⚠ 추정: 같은 검색어에 결과 집합이나 순서가 달라질 수 있다.
  - 업그레이드 뒤에는 색인을 다시 만들어야 한다(`manage.py update_index`, `load_initial_data.py:42`가 쓰는 명령).
- **완료 상태**: 확인 스크립트 ②의 검색어들에서 결과 제목 목록이 업그레이드 전과 같다. 달라지는 점이 있으면 그 차이를 알고 받아들이기로 기록한다.
- **직접 확인**: 업그레이드 후 `python manage.py update_index`를 실행하고, 확인 스크립트 ②의 전/후 `diff`를 본다. 브라우저로 `/search/?q=bread` 등도 직접 열어 본다.
- **얽힘**: 검색 묶음(P6, P11). P6이 풀려야 검색 화면이 뜬다.

## P15. 외부 연동 API 응답이 같은지
- [ ] 채택
- **종류**: 유지 기능 "외부 연동 API"를 깨뜨릴 수 있음 (`gap.md` 2번 표 "외부 연동 API 응답", 위험 중간)
- **근거**
  - [코드] `api.py:13-15`에 `pages`, `images`, `documents` 3개 엔드포인트가 등록되어 있다. `/api/v2/pages/`가 유지 대상이다(`request.md`).
  - [wheel] 8.1의 v2 API는 그대로 있고, `locale`이 기본 필드로 나온다(i18n이 켜져 있음: `settings/base.py:189`). 지금 응답에도 같은 항목이 있다.
  - [릴리스 노트] 8.0이 Pages, Images, Documents API의 접근 제한 처리에 대한 보안 수정(CVE 5건 중 3건이 API)을 넣었다. ⚠ 추정: 같은 요청에 돌려주는 항목이 줄거나 달라질 수 있다.
  - [릴리스 노트] 8.1은 v2 API를 유지하지만 8.2부터 경고, 9.0에서 제거 예정이다(이번 범위 밖, 다음 업그레이드의 위험).
- **완료 상태**: `/api/v2/pages/` 응답의 항목 이름과 값이 업그레이드 전과 같다(`request.md`의 기준).
- **직접 확인**: `runserver`를 켠 상태에서 확인 스크립트 ④를 전/후로 저장해 `diff`한다. 차이가 없어야 한다. 차이가 나면 어느 항목인지 기록한다.
- **얽힘**: 없음(서버가 기동한 뒤에는 독립적으로 확인할 수 있다).

## P16. 미디어 저장소 설정이 조용히 무시됨
- [ ] 채택
- **종류**: 유지 기능 "데이터(이미지)"를 운영에서 깨뜨릴 수 있음 (`gap.md` 3번 표 "미디어 저장소")
- **근거**
  - [코드] `settings/production.py:101`(`DEFAULT_FILE_STORAGE = '...S3Boto3Storage'`), `:110`(`...GoogleCloudStorage'`)
  - [릴리스 노트] Django 5.1에서 `DEFAULT_FILE_STORAGE`가 제거되었다. 에러는 나지 않고 **설정이 무시**되어 업로드가 로컬 디스크로 저장된다.
  - 개발 환경(SQLite, 로컬 미디어)에서는 드러나지 않고, 클라우드 저장소를 쓰는 운영에서만 문제가 된다.
- **완료 상태**: 운영 설정에서 파일 저장소가 클라우드 저장소 클래스로 잡힌다(`STORAGES` 설정으로 옮긴 상태).
- **직접 확인**: `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production`과 `AWS_STORAGE_BUCKET_NAME=x`를 지정하고 `python manage.py shell -c "from django.core.files.storage import default_storage as d; print(type(d))"`가 `FileSystemStorage`가 **아니다**.
- **얽힘**: 없음. 같은 파일의 `STATICFILES_STORAGE`(`production.py:92`)도 같은 이유로 `STORAGES`로 옮겨야 하므로, 고칠 때 한꺼번에 하는 것이 자연스럽다(아래 「올리지 않은 줄」 참고).

---

## 올리지 않은 줄

`gap.md`의 줄 중 문제로 올리지 않은 것과 이유다. 다른 문제에 합친 줄은 합친 곳을 적었다.

| `gap.md`의 줄 | 이유 |
|---|---|
| 2번 표 "메뉴 / ☰ 단추" | ☰ 접기는 정적 JS(`templates/base.html:42-43`)로 동작해 Wagtail 업그레이드와 무관하다. P13에서 눈으로 확인한다. |
| 2번 표 "블로그 순서·태그" | 경로 규칙과 정렬이 8.1에도 있고(`routable_page`가 wheel에 있음) taggit 7도 정렬을 유지한다. P13에서 눈으로 확인한다. |
| 2번 표 "빵 원산지·종류" | 모델·템플릿 구조가 바뀌지 않는다. P13에서 눈으로 확인한다. |
| 2번 표 "매장 영업시간·상태" | 영업 상태 판정(`locations/models.py:185-196`)이 Wagtail 기능을 쓰지 않는다. P13에서 눈으로 확인한다. |
| 2번 표 "문의 → 감사 화면" | 우려는 메일 헤더·본문 모양이고(Django 6.0의 메일 API 변경), `request.md`의 유지 항목은 "감사 화면이 뜬다"뿐이다. 감사 화면은 P13에서 확인한다. 메일 형식까지 지킬지는 정해지면 다시 올린다. |
| 2번 표 "이미지 렌더링" | 바뀌는 것은 새로 만들어지는 렌디션의 화질·크기뿐이다. "DB의 이미지가 그대로"는 원본 파일 기준이라 P9에서 본다. 이 저장소 이미지는 jpg·jpeg·png라 AVIF/WebP 변환 변경도 해당이 없다. |
| 2번 표 "사이트맵" | `request.md`에 없는 기능이고, 8.1의 변경(모든 로케일 포함)은 로케일이 1개뿐이라 달라질 가능성이 낮다. |
| 3번 표 "정적 파일 저장소 설정이 무시됨"(`production.py:92`) | 해시 파일명·압축만 사라지고 WhiteNoise 미들웨어는 남아 정적 파일은 계속 서빙된다. 유지 기능에 닿지 않는다. 다만 P16을 고칠 때 같은 `STORAGES` 설정으로 같이 옮기는 것이 자연스럽다. |
| 3번 표 "`USE_L10N`"(`settings/base.py:152`) | Django 5.0에서 제거되어 무시되지만 동작은 그대로다(4.0부터 기본값이 True). |
| 3번 표 "`DEFAULT_AUTO_FIELD`"(`settings/base.py:91`) | Django 6.0이 기본값을 바꿨으나 이 프로젝트가 `AutoField`를 명시해 둬서 영향이 없다. |
| 3번 표 "디버그 툴바가 항상 로드됨", "오래된 운영 패키지 핀" | 별도 문제로 올리지 않고 P2에 합쳤다. |
| 4번 "확인하지 못한 것" | 줄이 아니라 열린 질문이라 문제로 올리지 않았다. 아래 「열린 질문」에 해당 문제와 연결해 적었다. |

## 열린 질문 (`gap.md` 4번에서 옮김)

| 열린 질문 | 영향받는 문제 |
|---|---|
| 2.16에서 8.1로 한 번에 `migrate`해도 되는지, 중간 단계를 거쳐야 하는지 | P7, P8, P9 |
| Wagtail 8.1이 새로 요구하는 설정(`django-tasks` 등)이 있는지 | P2, P13 |
| `wagtail-modeladmin`의 새 설정 방식 | P5 |
| 검색·API 응답이 실제로 얼마나 달라지는지 | P14, P15 |
| ES를 계속 쓸 것인지(선행 결정) | P11 |

## 확인 스크립트

먼저 **DB를 복사**해 두고(`copy bakerydemo\..\bakerydemodb bakerydemodb.before` 등), **복사본에만** `migrate`를 돌린다. 업그레이드 전(지금 `.venv`)에 `*_before`로 저장하고, 후에 `*_after`로 저장해 비교한다. `wagtail.core`/`wagtail` import 경로가 버전마다 달라서 둘 다 받게 썼다.

**① 모든 공개 페이지가 같은 상태 코드인지**
```
python manage.py shell -c "
from django.test import Client
try: from wagtail.models import Page
except ImportError: from wagtail.core.models import Page
c=Client()
for p in Page.objects.live().public().exclude(depth=1).order_by('path'):
    if p.url: print(c.get(p.url, HTTP_HOST='localhost').status_code, p.url)
" > pages_<before|after>.txt
```

**② 검색 결과 비교** (검색어는 바꿔도 된다)
```
python manage.py shell -c "
from django.test import Client
c=Client()
for q in ['bread','chocolate','rye','london']:
    r=c.get('/search/', {'q':q}, HTTP_HOST='localhost')
    print(q, [str(x.specific) for x in r.context['search_results']])
" > search_<before|after>.txt
```

**③ 데이터 개수와 목록**
```
python manage.py shell -c "
from wagtail.images.models import Image
try: from wagtail.models import Page
except ImportError: from wagtail.core.models import Page
print('pages', Page.objects.count(), 'images', Image.objects.count())
for p in Page.objects.order_by('path'): print(p.id, p.url_path, p.title)
for i in Image.objects.order_by('id'): print(i.id, i.title, i.file.name, i.file.storage.exists(i.file.name))
" > data_<before|after>.txt
```
이미지 줄의 마지막 값이 모두 `True`여야 한다.

**④ API 응답** (`runserver`를 켠 상태에서)
```
curl -s "http://localhost:8000/api/v2/pages/?limit=50" | python -m json.tool > api_pages_<before|after>.json
```

비교는 전/후 파일을 `diff`(PowerShell은 `fc` 또는 `Compare-Object`)로 본다. 전후를 같은 주소로 돌려야 `html_url`이나 파일 경로가 호스트 때문에 달라지는 것을 피할 수 있다.
