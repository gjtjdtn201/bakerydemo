# bakerydemo 업그레이드 검증 기준

- 검증 기준 = 올리기 전후에 「됐다」를 무엇으로 말하는지 적은 문서다. 사람이 읽는 말(기능 · 완료 기준)과 기계가 확인하는 값(명령 · 숫자)을 함께 둔다.
- 기준 판: 2022년 원본(`e6ce35a`와 같은 코드 — Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22, `.venv`). 문제 기록은 `notes/problems.md`, 차이 분석은 `notes/gap.md`.
- **기대값은 업무 규칙으로 계산한 값이 아니라 2022년 원본이 실제로 낸 출력이다.** 기대값을 만드는 일은 올리기 전에, 원본 코드 · 원본 `.venv` · 원본 DB로 한 번만 한다. 만든 뒤에는 고치지 않는다(`tests/expected/`는 CLAUDE.md 「폴더」에서 고치지 않는 곳이다).
- 지킬 기능의 근거는 `notes/request.md`의 「유지할 기능」이다. `notes/keep.md`는 이 저장소에 없다(추측: 아직 만들지 않았다).

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능 · 완료 기준 · 변경 범위 | 올리기 전 | 이 문서를 쓴 Claude, 승인은 사람 |
| 기대값 칸(「상태」) | 기대값을 만든 뒤 | 사람이 확인하고 Claude가 칸만 채운다 |

## 목표

Wagtail 2.16.3 → **8.1**, Django 4.0.10 → **6**, Python 3.10.22 → **3.12**로 한 번에 올린다(중간 판 없음, CLAUDE.md 「공통 규칙」). 올린 뒤에도 아래 「유지할 기능」이 2022년 원본과 같은 출력을 낸다.

## 유지할 기능

「기대값」은 2022년 원본이 낸 출력이다. 지금은 `tests/` 폴더도 `tests/expected/`도 없어서 **기대값이 하나도 없다**(`Glob tests/**` 결과 없음, 2026-12-14 확인). 「상태」가 「없음」인 기능은 완료 기준 3번을 통과할 수 없다.

| 번호 | 기능 (사람이 읽는 이름) | 무엇을 기대값으로 삼나 | 기대값 상태 | 깨질 수 있는 문제 |
|---|---|---|---|---|
| K1 | 메뉴(☰) | 메인 메뉴 항목의 이름 · 순서 · 링크 (`navigation_tags.py`가 만든 화면) | 없음 | P3 |
| K2 | 블로그(순서 · 태그) | 블로그 목록의 글 순서, 태그별 목록의 글 | 없음 | P3 P4 P8 |
| K3 | 빵(원산지 · 종류) | 빵 목록과 상세의 원산지 · 종류 값 | 없음 | P3 P4 P8 |
| K4 | 매장(영업시간 · 상태) | 매장 상세의 영업시간 · 영업 상태 | 없음 | P3 P4 P8 |
| K5 ★ | 검색 | 질의별 결과 목록(순서 포함), 빈 질의 | 없음 | P6 P14 |
| K6 | 문의(감사 화면) | 문의 제출 뒤 감사 화면의 글자 | 없음 | P3 P4 |
| K7 ★ | 외부 연동 API | `/api/v2/pages/`의 항목 이름 · 값(JSON) | 없음 | P15 |
| K8 ★ | 데이터(DB 페이지 · 이미지) | 페이지 · 이미지 개수와 내용 | 아래 「데이터 기준」 | P7 P8 P9 P16 |

★ = `notes/problems.md`가 「깨질 수 있음」으로 올린 것. ★은 결과가 갈리는 값(예: 결과가 0건 · 1건인 질의)과 한 칸 넘은 값을 함께 기대값에 넣는다.

### 데이터 기준 (2022 원본 DB — 읽기 전용으로 잰 값)

원본 DB는 저장소 루트의 `bakerydemodb`(SQLite, git이 무시한다, 2026-12-14 측정).

| 항목 | 값 |
|---|---|
| 파일 크기 · 수정 시각 | 1,228,800바이트 · 2026-12-14 10:36:11 |
| sha256 | `f69b5d0cc54fda17e5fbe3f8911648baef1f6231061663edddec6a1e25ca5917` |
| `wagtailcore_page` 행 | 31 |
| `wagtailimages_image` 행 | 37 |
| `wagtailsearch_query` · `…querydailyhits` 행 | 3 · 3 |
| `wagtailforms_formsubmission` 행 | 1 |
| `django_migrations` 행 | 185 |
| `bakerydemo/media/` 크기 | 6.4MB |

## 완료 기준

「됐다」는 아래를 **모두** 명령 출력으로 보여 줄 때만 말한다. 보고 표의 근거 칸에 명령과 출력 줄을 붙인다. 보여 주지 못한 줄은 「추측」이다.

| 번호 | 확인 | 명령 (저장소 루트, CLAUDE.md 「실행 환경」) | 통과 조건 |
|---|---|---|---|
| C1 | 판 | 앱 Python으로 `-c "import sys,django,wagtail; print(sys.version, django.get_version(), wagtail.__version__)"` | Python 3.12.x · Django 6.x · Wagtail 8.1.x |
| C2 | 설정 점검 | `manage.py check` | 종료 코드 0, `System check identified no issues` |
| C3 | 마이그레이션 | `manage.py makemigrations --check --dry-run` | `No changes detected` |
| C4 | 테스트가 돌았다 | `manage.py test` | 종료 코드 0 **그리고** `Ran N tests`에서 N ≥ 1, N = 유지할 기능마다 기대값을 읽는 테스트 수(K1~K8) 이상. **`Ran 0 tests … OK`는 실패다**(지금이 그 상태다) |
| C5 | 기대값과 같다 | `manage.py test`가 `tests/expected/`의 파일을 읽어 비교 | K1~K8 모두 같다. 하나라도 다르면 테스트 · 기대값은 그대로 두고 멈춘다 |
| C6 | 기대값이 그대로다 | 사람이 기대값을 만들어 커밋한 뒤, 올리는 동안 `git status` · `git diff -- tests/expected` | 변경 없음 |
| C7 | 데이터가 남았다 | **복사본** DB에서 마이그레이션 뒤 위 「데이터 기준」의 행 수를 센다 | 페이지 31 · 이미지 37 · 검색 질의 3 · 문의 제출 1 이상, 페이지 본문이 같다 |
| C8 | 원본이 그대로다 | 원본 `bakerydemodb`의 sha256 · 원본 `.venv`의 `pyvenv.cfg` · `pip freeze` | sha256이 위 값과 같고, 원본 `.venv`는 Python 3.10.22 · Wagtail 2.16.3 그대로 |
| C9 | 커밋에 셋업이 안 끼었다 | 커밋 전 `git status --short` · `git diff --cached --stat` | 「변경 범위」에 없는 파일이 없다(`.venv*` · DB · 미디어 · `harness/results/` 제외 확인) |

## 변경 범위

올릴 때 고쳐도 되는 파일과 고치지 않을 파일. 고칠 파일은 `grep`으로 뽑은 목록이다(2026-12-14).

**고칠 파일**

| 구분 | 파일 | 문제 |
|---|---|---|
| 앱 코드 | `bakerydemo/base/blocks.py` · `base/models.py` · `base/templatetags/navigation_tags.py` · `base/wagtail_hooks.py` · `base/management/commands/load_initial_data.py` | P3 P4 P5 P12 |
| 앱 코드 | `bakerydemo/blog/models.py` · `breads/models.py` · `locations/models.py` | P3 P4 P8 |
| 앱 코드 | `bakerydemo/search/views.py` · `bakerydemo/urls.py` | P3 P6 |
| 설정 | `bakerydemo/settings/base.py` (`modeladmin` · `wagtailfontawesome` · `USE_L10N` · 검색 `INDEX`) · `settings/production.py` (스토리지 · Elasticsearch) | P2 P5 P10 P11 P16 |
| 마이그레이션(import만) | `base/migrations/0001 · 0002` · `blog/migrations/0001 · 0003` · `breads/migrations/0001 · 0003` · `locations/migrations/0001 · 0003` | P7 |
| 의존성 | `requirements/base.txt` · `requirements/production.txt` · `requirements.txt` (고치기 전에 사람에게 묻는다) | P1 P2 |
| 데이터 | **복사본** DB (원본 `bakerydemodb`가 아니다) | P8 P9 |
| 새 파일 | `harness/CONTRACT.md` · `tests/` 아래 테스트 · `notes/` 기록 | — |

**고치지 않을 파일**

| 파일 | 이유 |
|---|---|
| `tests/expected/**` | 2022 원본의 실제 출력이 기준이다. 사람이 만들고 커밋한 뒤 고치지 않는다 |
| 원본 `bakerydemodb` · 원본 `.venv` | 「원본」이 기준이다(C8). 올리는 일은 복사본 · 새 환경에서 한다 |
| `bakerydemo/media/**` | 데이터 기준(K8). 이미지 내용을 바꾸지 않는다 |
| `bakerydemo/templates/**` · `static/**` | 화면 출력이 기준이다. 템플릿이 막힌다는 근거가 나오기 전에는 건드리지 않는다(추측: 일부 템플릿 태그가 바뀔 수 있다 — 24개 템플릿이 `wagtailcore_tags`를 읽는다) |
| 기존 마이그레이션의 필드 정의 | import 줄만 고친다(P7). 필드 · 의존성 줄은 그대로 |
| `.claude/` · `CLAUDE.md` | 묻고 고친다 |

## 하지 말 것

- 테스트가 실패했는데 테스트 · 기대값을 고쳐 통과시키지 않는다. 멈추고 이유를 보고한다.
- 지금(올린 뒤) 코드를 돌려 나온 값을 기대값으로 적지 않는다. 기대값은 2022 원본 출력만이다.
- 커밋 · 태그 · push는 사람이 한다.
