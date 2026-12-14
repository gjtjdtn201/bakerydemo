# Wagtail 8.1 · Django 6 · Python 3.12 업그레이드: 막는 것과 깨질 수 있는 것

작성일: 2026-12-14. 아무것도 고치거나 설치하지 않고 조사만 했다.

판단 근거는 네 가지다.
- **코드**: 이 저장소의 파일을 읽었다.
- **PyPI**: 패키지의 공개 메타데이터를 봤다.
- **wheel**: Wagtail 8.1 배포 파일을 임시 폴더에 받아 내용을 열어 봤다.
- **릴리스 노트**: Wagtail 2.16~8.1과 Django 5.0~6.1의 공식 노트를 읽었다.

실제로 업그레이드를 돌려 본 결과는 아니다. 확인한 것과 **⚠ 추정**을 구분해 표시했다.

현재 환경: `.venv`는 Python 3.10.22. 로컬 DB는 `wagtailcore` 마이그레이션 0066까지 적용된 Wagtail 2.16 상태이고, 페이지 31개와 이미지 37개가 들어 있다.

## 1. 올리기를 막는 것 (이대로는 서버가 뜨지 않거나 `migrate`가 안 됨)

| # | 막는 것 | 근거 (파일:줄) | 목표 버전에서의 상태 |
|---|---|---|---|
| 1 | Python 버전 | `runtime.txt:1`(3.10.2), `Dockerfile:1`(`python:3.9-slim`)과 `:33`(`python3.9 -m venv`), `.venv`는 3.10.22 | Wagtail 8.1은 3.11 이상(PyPI), Django 6.0은 3.12 미만 지원을 끊었다(릴리스 노트). 이 PC의 시스템 Python은 3.12.1이라 가상환경 재생성은 가능하다. |
| 2 | 의존성 핀이 서로 충돌 | `requirements/base.txt:1` Django<4.1, `:3` wagtail<2.17, `:4` wagtailfontawesome<1.2, `:5` debug-toolbar<4 | 8.1은 Django 5.2 이상, 새 의존성(`modelsearch`, `django-tasks`, `django-ninja` 등)을 요구한다. |
| 3 | `wagtail.core` 제거 | `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `navigation_tags.py:3`, `search/views.py:5`, `load_initial_data.py:8`, `urls.py:9`, 앱 등록 `settings/base.py:60` | 8.1 wheel에 `wagtail/core/`가 없다(5.0에서 제거). |
| 4 | `edit_handlers`와 옛 패널 클래스 제거 | `base/models.py:8-19`(`StreamFieldPanel`, `ImageChooserPanel`, `PageChooserPanel`), `blog/models.py:13,16,18`(`SnippetChooserPanel` 포함), `breads/models.py:7-9,14`, `locations/models.py:10,13` | wheel에 `wagtail/admin/edit_handlers`와 `wagtail/snippets/edit_handlers`가 없다. `images/edit_handlers.py`는 비교용 클래스만 남았다. |
| 5 | `modeladmin` 제거 | `base/wagtail_hooks.py:1-2`와 `:71-72`, `settings/base.py:57` | 6.0에서 제거됐다. 외부 패키지 `wagtail-modeladmin 2.5.0`이 Wagtail 7.0 이상과 Django 6.1을 지원한다(PyPI). |
| 6 | `Query` 모델 이동 | `search/views.py:6` `from wagtail.search.models import Query` | wheel의 `search/models.py`에는 `IndexEntry`뿐이고, `Query`는 `contrib/search_promotions`에 있다(이미 `base.py:44`에 설치돼 있음). |
| 7 | 옛 마이그레이션이 `wagtail.core.*`를 import | `base` 0001·0002, `blog` 0001·0003, `breads` 0001·0003, `locations` 0001·0003에 모두 36줄(예: `base/migrations/0001_initial.py:7-8`) | Django는 모든 마이그레이션 파일을 읽으므로, 이것 하나로 `manage.py migrate`가 실패한다. |
| 8 | StreamField 칼럼이 TEXT | 로컬 DB의 `blog_blogpage.body` 타입이 `text`(실측). StreamField 모델은 7개 필드(`base` 4, `blog`, `breads`, `locations`) | 8.1의 StreamField는 JSON 기반이다. Wagtail 3.0 노트가 "새 마이그레이션을 만들고 실행하라"고 안내한다. |
| 9 | `wagtailfontawesome` | 앱 등록 `settings/base.py:65`, 템플릿 태그 `templates/includes/head.html:30-31`(모든 화면) | 1.2.1 wheel의 `wagtail_hooks.py`가 `wagtail.core.hooks`와 `pkg_resources`를 import한다. ⚠ 8.1에서는 시작 때 ImportError가 날 가능성이 크다(실행은 안 해 봄). 핀(`<1.2`)은 더 옛 판이다. |
| 10 | 운영용 Elasticsearch 설정 | `settings/production.py:54`(`elasticsearch5` 백엔드), `:51`(`RequestsHttpConnection` import), `requirements/production.txt:2`(`elasticsearch==5.5.3`) | ES 5/6 백엔드는 6.0에서 제거됐다. `RequestsHttpConnection`은 ⚠ 새 클라이언트에 없을 가능성이 크다(미확인). `ELASTICSEARCH_ENDPOINT`를 설정할 때만 걸린다. |
| 11 | 초기 데이터 로드(`load_initial_data`) | `base/management/commands/load_initial_data.py:41`이 `bakerydemo.json`을 불러온다. 이 파일에 `wagtailsearch.query`와 `wagtailsearch.querydailyhits`(각 3건)가 있고, `wagtailcore.grouppagepermission`이 옛 필드 `permission_type`을 쓴다. | 두 검색 모델은 `wagtailsearchpromotions`로 옮겨졌다(wheel). 8.1의 `GroupPagePermission`은 `permission` 외래키다. ⚠ 둘 다 `loaddata`에서 실패할 것으로 추정한다. 새 환경을 만들 때 걸리고, 기존 DB는 해당 없다. |

## 2. 올리면 깨질 수 있는 기능 (체크리스트 항목별)

위험은 **높음 / 중간 / 낮음**으로 표시했다. "낮음"은 위 1번 표의 막는 것을 먼저 고쳤다는 가정이다.

| 유지 항목 | 위험 | 근거와 내용 |
|---|---|---|
| 전 화면 공통 | **높음** | 위 3·4·7·9번 중 하나만 남아도 서버가 안 뜬다. `head.html:30-31`의 `{% fontawesome_css %}`는 모든 화면이 쓰므로, 아이콘 패키지 문제는 전 화면 문제다. |
| 메뉴 / ☰ 단추 | 낮음 | ☰는 정적 JS(`templates/base.html:42-43`의 jQuery 1.12.4와 bootstrap.js 3.3.7)로 동작하고 Wagtail 버전과 무관하다. 메뉴 항목은 `navigation_tags.py:16-20`의 `Site.find_for_request`를 쓰는데, 이름 변경만 고치면 된다. |
| 블로그 순서·태그 | 낮음 | 경로 규칙 `blog/models.py:181-182`는 8.1에도 있다(`routable_page`가 wheel에 있음). 정렬 `-date_published`(`:167`)는 쿼리만 쓰므로 변화가 없다. 태그 목록 정렬(`:218`)은 taggit 7.0이 `__lt__`를 유지한다(wheel 확인). |
| 빵 원산지·종류 | 낮음 | `ParentalManyToManyField`와 FK 구조는 그대로다. 순서와 12개 페이지 나눔(`breads/models.py`)은 Wagtail과 무관하다. |
| 매장 영업시간·상태 | 낮음 | `locations/models.py:185-196`은 Wagtail 기능 없이 `datetime.now()`와 쿼리만 쓴다. 문구는 템플릿(`location_page.html:19-23`)에 있다. |
| 검색 | **중간~높음** | (a) `views.py:6`은 위 6번에 걸린다. (b) DB 검색 엔진이 바뀌었다. `wagtail/search/models.py`에는 `IndexEntry`뿐이고 의존성에 `modelsearch`가 새로 생겼다. ⚠ 업그레이드 후 `update_index` 재색인이 필요하고, 결과 집합과 순서가 달라질 수 있다. (c) `Query.get`/`add_hit`는 새 위치에 있다(wheel 확인). 기존 `wagtailsearch_query` 3행이 새 테이블로 이관됐는지는 확인하지 않았다(5.0 노트는 이관 명령을 안내함). |
| 문의 → 감사 화면 | 낮음~중간 | `FormPage(AbstractEmailForm)`(`base/models.py:342`)는 8.0 노트의 변경(`submissions_list_view_class`)을 쓰지 않아 해당이 없다. `FormField`의 `related_name='form_fields'`(`:339`)는 6.4에서 생긴 검증을 통과한다. 다만 Django 6.0이 메일 생성을 "modern email API"로 바꿨다. ⚠ 메일 헤더와 본문 모양이 미세하게 달라질 수 있다(개발 설정은 콘솔 출력). 문의 폼에 URL 필드가 없어서(fixture: singleline, email, dropdown, multiline) Django 6의 `URLField` https 기본값 변경은 영향이 없다. |
| 외부 연동 API 응답 | **중간** | `api.py` 구조는 그대로 8.1에 있다. `locale` 항목은 i18n이 켜져 있어(`settings/base.py:189`) 기본 필드로 나오고, 지금도 같다(wheel의 `serializers.py`, `views.py` 확인). 다만 8.0이 Pages, Images, Documents API의 **접근 제한 처리 보안 수정**(CVE 5건 중 3건이 API)을 넣었다. ⚠ 같은 요청에 돌려주는 항목이 줄거나 달라질 수 있어, 업그레이드 전후 응답을 비교해야 한다. 8.1은 v2 API를 유지하지만 8.2부터 경고가 나고 9.0에서 빠진다. |
| 데이터(페이지·이미지) | **중간** | 2.16 → 8.1로 한 번에 건너뛰어도 되는지는 확인하지 못했다. 건너뛰는 구간에 `PageRevision` → `Revision` 교체(4.0)와 `content_json` → `content` JSON 변환(3.0)이 있다. 현재 DB의 `pagerevision`은 0행이라 부담은 적다. StreamField 변환(위 8번)이 핵심이다. ⚠ DB 복사본으로 `migrate`를 먼저 시험해야 한다. |
| 이미지 렌더링 | 낮음 | 8.0의 "AVIF/WebP를 PNG로 바꾸지 않음"은 이 저장소 이미지(jpg·jpeg·png)에 해당이 없다. 7.3이 JPEG/AVIF 기본 품질을 낮춰서, **새로 만들어지는 렌디션**만 화질·크기가 달라질 수 있다. |
| 사이트맵 | 낮음 | 8.1은 모든 로케일 페이지를 넣는다(i18n 켜짐). 지금 로케일이 1개(`wagtailcore_locale` 1행)라 달라질 게 없을 가능성이 크다. |

## 3. 에러 없이 조용히 바뀌는 것

| 항목 | 근거 | 내용 |
|---|---|---|
| 정적 파일 저장소 설정이 무시됨 | `production.py:92` `STATICFILES_STORAGE` | Django 5.1에서 제거돼 **에러 없이 무시**된다. WhiteNoise의 해시 파일명·압축이 사라진다. `STORAGES` 설정으로 바꿔야 한다. |
| 미디어 저장소(S3/GCS) 설정이 무시됨 | `production.py:101`, `:110` `DEFAULT_FILE_STORAGE` | 위와 같은 이유로, 업로드 이미지가 클라우드가 아니라 **로컬 디스크로 조용히 저장**된다. |
| `USE_L10N` | `settings/base.py:152` | Django 5.0에서 제거돼 무시된다. 동작은 그대로다(4.0부터 기본값이 True였음). |
| `DEFAULT_AUTO_FIELD` | `settings/base.py:91` | Django 6.0이 기본값을 `BigAutoField`로 바꿨지만, 이 프로젝트는 `AutoField`를 명시해 둬서 영향이 없다. |
| 디버그 툴바가 항상 로드됨 | `settings/base.py:66,78`, `urls.py:5,20` | 운영에도 설치돼 있어야 하는 구조다. `<4` 핀을 풀어야 한다. 9.0.0은 Django 5.2~6.1을 지원한다(PyPI). |
| 오래된 운영 패키지 핀 | `production.txt:4,7,8,9,10,12,14` | `dj-database-url 0.4.1`, `whitenoise<5.1`, `boto3 1.9.189`, `google-cloud-storage 1.20.0`, `django-storages<1.9`, `botocore<1.13`, `django-redis 5.2.0`. PyPI의 최신판은 모두 Python 3.10 이상, 다수는 3.12 이상을 표시한다. ⚠ 옛 핀이 3.12에서 설치·동작하는지는 확인하지 않았다. |

## 4. 확인하지 못한 것

- 실제 설치와 `migrate` 실행(2.16에서 8.1로 직행 가능 여부 포함)
- Wagtail 8.1에서 새로 요구하는 설정(`django-tasks` 등)이 있는지
- `wagtail-modeladmin`의 새 설정 방식
- 검색 결과의 실제 변화
- API 응답의 실제 변화

검색과 API는 업그레이드 **전에** 지금 응답을 스냅숏으로 저장해 두면, 나중에 같은 것을 비교할 수 있다.
