# 완료 조건 확인 보고 — 원본 vs 지금 (확인만 했고 고치지 않았다)

기준: 2022 원본(태그 `legacy-start`, `.venv`) ↔ 지금 작업 트리(`.venv312`, 커밋하지 않은 수정 포함). 확인한 날: 2026-12-14.

## 1. 결론

**완료 조건에 아직 오지 않았다.** 판과 앱 기동은 목표에 맞는다. 기능 중심 테스트는 32개 중 27개 통과, **5개 실패**(전부 검색 결과 변화 때문)다. 실제 DB는 올리지 않았고, 커밋·push도 하지 않았다.
이 보고를 쓰는 동안 앱·테스트·기대값은 고치지 않았다. (이 보고 직전까지 한 수정은 §7에 적었다.)

## 2. 다섯 항목 한눈에

| 항목 | 원본 | 지금 | 완료? | 근거 |
|---|---|---|---|---|
| 판 | Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3 | Python 3.12.16 · Django 6.0.11 · Wagtail 8.1.1 | 충족 | 아래 명령 ①, `manage.py check` → `no issues`, `makemigrations --check --dry-run` → `No changes detected` |
| 기능 중심 테스트 | 32개 통과(원본 `.venv`, 7.8초) | 32개 실행, 27 통과 · **5 실패** · 건너뜀 0 | **미충족** | 명령 ② |
| 화면 | — | 32개 확인 항목 중 27개가 원본과 같음, 5개 다름 | **미충족** | 명령 ③ (§5) |
| 데이터 | 실제 DB 그대로(sha `f69b5d0c…`) | 실제 DB는 아직 안 올림. 사본으로 시험 이전만 함 | 미완 | 명령 ④ (§6) |
| 커밋 | `legacy-start` · `baseline-upgrade` · `baseline-tests` | 업그레이드 커밋 없음. 변경 25건이 미커밋. 원격 `origin/main`은 `1e8b8cde`로 로컬 `d2e283be`보다 뒤 | 미충족 | 명령 ⑤ |

### 근거 명령과 출력

① `.venv312\Scripts\python.exe -c "import sys,django,wagtail;…"` → `3.12.16 6.0.11 8.1.1` / 원본 `.venv` 같은 명령 → `3.10.22 4.0.10 2.16.3`
② `BAKERY_GOLDEN_DIR=harness/golden_staging  .venv312\Scripts\python.exe manage.py test` → `Ran 32 tests` · `FAILED (failures=5)`. 실패: `test_k5_1_results_orig_bug` · `test_k5_2_empty_and_none_orig_bug` · `test_k5_3_header_form_target` · `test_k6_2_submit_ok` · `test_k7_2_pages_query`.
③ 임시 스크립트로 케이스 32개를 새 코드에서 다시 돌려 원본 기록과 값별로 비교 → `같음 27 / 전체 32`. 다른 것: K5-1 · K5-2 · K5-3 · K6-2 · K7-2.
④ 원본 DB를 읽기 전용으로 열어 센 값: 페이지 31 · 이미지 37 · 검색 질의 3 · 일별 조회 3 · 문의 1 · pagerevision 0. 사본(저장소 밖 임시 폴더)에서 `manage.py migrate` → 종료 코드 0.
⑤ `git log` · `git tag -l` · `git status --short`(25줄) · `git rev-parse origin/main` vs `HEAD`.

원본 보존 확인: 실제 DB sha256 `f69b5d0cc54fda17…` 그대로, `.venv/pyvenv.cfg` `e65d1dd2df0c6266…` 그대로, `legacy-start` = `8ffc78e8` 그대로.

## 3. 테스트: 건너뛴 것 · 줄어든 것

| 점검 | 결과 | 근거 |
|---|---|---|
| 건너뜀(skip) | 0개. 테스트 파일에 `skip` 데코레이터 없음(`tests/helpers.py`의 `self.skip`은 HTML 읽기용 카운터) | `grep -nE "skip|expectedFailure|SkipTest" tests/*.py` |
| 고정 때보다 줄었나 | 줄지 않음. 고정 때 32개, 지금 실행 32개, 비교 스크립트가 도는 등록 케이스 32개 | `Ran 32 tests`, 비교 출력 `전체 32` |
| 테스트·기대값을 고쳤나 | 안 고침. 커밋 `d2e283b` 이후 `tests/`, `harness/capture_golden.py`, `harness/mutation_check.py` 변경 없음 | `git diff --stat d2e283b -- tests harness/…` 빈 출력 |
| ⚠ 기대값 위치 | 기대값 폴더가 아직 없다. 지금은 임시 폴더 `harness/golden_staging/`를 `BAKERY_GOLDEN_DIR`로 가리켜 돌렸다. 폴더 없이 돌리면 32개 모두 실패하게 설계됨 | `ls tests` → `__init__.py helpers.py snapshots.py test_features.py` |
| ⚠ 테스트가 쓰는 예제 데이터를 바꿨다 | `bakerydemo/base/fixtures/bakerydemo.json`을 새 판 모델에 맞게 고쳤다(§7). 테스트 파일은 아니지만 테스트가 이 파일을 읽는다 | `git diff --stat` 12줄 추가·12줄 삭제 + 페이지 31개에 locale 줄 추가 |

## 4. 키 파일 `notes/decisions.md`

`notes/decisions.md`는 **존재하지 않는다**(`ls notes/decisions.md` → `No such file`). `notes/`에는 `gap.md keep.md problems.md request.md`만 있다. 그래서 이 보고는 사용자가 내린 판단을 대화 기록에서만 읽었고, 파일로 대조하지 못했다.

## 5. 화면 — `notes/keep.md` 줄마다

「같음」 = 원본 기록과 새 코드 출력을 값별로 비교해 차이 0. 화면은 사람 눈이 아니라 텍스트·링크·순서를 읽는 방식이다(keep.md 8줄 방식).

| keep.md 줄 | 결과 | 유저가 보는 것이 달라졌나 | 근거 |
|---|---|---|---|
| K1-1 홈 위 메뉴 | 같음 | 아니오 | 명령 ③ |
| K1-2 모든 화면 같은 메뉴 | 같음 | 아니오 | 〃 |
| K1-3 메뉴·로고 링크 열림 | 같음 | 아니오 | 〃 |
| K1-4 ☰ 단추 → `#main-navigation` | 같음(단추 이름 · 가리키는 곳 · 자리 존재) | 아니오. 단, 펼쳐지는 동작(JS)은 이 테스트가 못 본다 | 〃 · keep.md 「못 지키는 것」 |
| K1-5 홈 본문·추천 링크 | 같음 | 아니오 | 〃 |
| K2-1 블로그 목록·날짜순·태그 | 같음 | 아니오 | 〃 |
| K2-2 태그 → 그 태그 글만 | 같음 | 아니오 | 〃 |
| K2-3 ⚠ 태그 링크 끝 `/` 없음 · 301 | 같음 | 아니오(원본 버그 그대로) | 〃 |
| K2-4 없는 태그 → 목록 302 | 같음 | 아니오 | 〃 |
| K2-5 글 화면 6개 | 같음 | 아니오 | 〃 |
| K3-1 빵 목록·원산지·종류 | 같음 | 아니오 | 〃 |
| K3-2 쪽 번호 이상값 | 같음 | 아니오 | 〃 |
| K3-3 빵 상세 11개 | 같음 | 아니오 | 〃 |
| K4-1 매장 목록·링크 | 같음 | 아니오 | 〃 |
| K4-2 매장 상세 영업시간·주소 | 같음 | 아니오 | 〃 |
| K4-3 영업 상태 문구 | 같음 | 아니오 | 〃 |
| **K5-1** 검색 결과 | **다름** | **예** | 아래 표 |
| **K5-2** 질의 없음·공백·결과 없음 | **다름**(`bread` 쪽 2번째 쪽 결과 목록) | **예** | 아래 표 |
| **K5-3** 머리말 검색창 → 결과 | **다름**(`bread` 결과 목록) | **예** | 아래 표 |
| K5-4 검색어 기록 | 같음(chocolate 2 · london 3 · circus 1 · bread 2 · newterm 1) | 아니오 | 명령 ③ |
| K6-1 문의 폼 5칸 | 같음 | 아니오 | 〃 |
| **K6-2** 문의 보내기 → 감사 화면 | 감사 문구 · 메일 1통(제목 · 받는이 · 보낸이) · 저장 1→2건 **같음**. 다른 것은 저장된 문의 내용이 문자열(JSON 글)에서 사전(dict)으로 바뀐 1줄뿐 | **아니오**(유저 화면은 같음. 관리자가 보는 내부 저장 형태가 바뀜) | 명령 ③ |
| K6-3 빈 칸 → 저장 안 됨 | 같음 | 아니오 | 〃 |
| K6-4 잘못된 값 → 저장 안 됨 | 같음 | 아니오 | 〃 |
| K7-1 `/api/v2/pages/` 목록 | 같음 | 아니오 | 〃 |
| **K7-2** API 조합 질의 | **다름**(`search=bread` 한 질의만. 나머지 `type`/`limit`/`offset`/`order`/`child_of`는 같음) | **예**(API 응답 항목 수 6 → 5) | 아래 표 |
| K7-3 페이지 상세 10개 | 같음 | 아니오 | 〃 |
| K7-4 오류 응답 | 같음 | 아니오 | 〃 |
| K8-1~K8-4 데이터(테스트 DB) | 같음 | 아니오. 단 테스트 DB는 예제 데이터를 새로 넣은 것이라 실제 DB는 §6 | 〃 |

### 달라진 검색 결과 (유저가 보는 결과가 달라짐)

질의 11개를 원본 기록과 비교한 출력:

| 검색어 | 원본 | 지금 | 빠진 것 | 남은 것의 순서 |
|---|---|---|---|---|
| `bread` | 6건 | 5건 | **Bagel**(빵) | 같음 |
| `baking` | 5건 | 4건 | **Bammy**(빵) | 같음 |
| `soda` | 4건 | 3건 | **Bammy**(빵) | 같음 |
| chocolate · london · circus · yeast · Reykjavik · ICELANDIC · Höfn · the | 같음 | 같음 | 없음 | 같음 |

- 사용자가 받아들일지 정할 것: 「`bread` 검색에서 Bagel 빵이 사라진다」, 「`baking`·`soda` 검색에서 Bammy 빵이 사라진다」. 늘어난 결과는 없다. API `search=bread`도 같은 이유로 6 → 5건.
- 같은 예제 데이터를 쓰는 원본과 새 판을 나란히 돌린 진단에서, 두 판 모두 검색 대상 필드(`title`, `body`, 자동완성 `title`)는 같고 DB 검색 엔진은 `wagtail.search.backends.database.sqlite`(원본) → `modelsearch.backends.database.sqlite`(새 판)로 바뀌어 있었다. 픽스처의 Bagel `body`는 `[]`(빈 목록)로 둘이 같다.
- **원인은 「추측」이다**: 새 검색 엔진(`modelsearch`)의 일치 규칙이 원본과 달라 이 둘이 빠진 것으로 보이나, 왜 원본이 Bagel을 `bread`에 맞췄는지는 확인하지 못했다.

## 6. 데이터

| 확인 | 원본(실제 DB) | 사본에 올린 뒤 | 달라졌나 | 근거 |
|---|---|---|---|---|
| 페이지 수 | 31 | 31(공개 31 · 블로그 6 · 빵 11) | 아니오 | 명령 ④ |
| 이미지 수 | 37 | 37 | 아니오 | 〃 |
| 문의 저장 | 1 | 1 | 아니오 | 〃 |
| 본문(StreamField) | 블로그 6개 글 TEXT | 블로그 글 본문 읽힘(블록 2개: 문단 · 이미지) · 홈 200 · 블로그 글 200 | 아니오 | 사본에서 `manage.py shell` |
| **검색 질의 기록** | **3행**(chocolate · london · circus) | **0행** | **예 — 데이터 손실** | 사본: `wagtailsearchpromotions_query` 0 |
| **검색 일별 조회** | **3행** | **0행** | **예 — 데이터 손실** | 사본: `wagtailsearchpromotions_querydailyhits` 0 |
| pagerevision | 0 | 0 | 아니오 | 〃 |

- 새 판의 이전 단계(`wagtailsearchpromotions.0004_copy_queries`)가 돌았는데도 질의 기록이 복사되지 않았다. 이유는 「추측」(원본 앱 테이블 이름이 `wagtailsearch_query`이고 새 판은 먼저 `wagtailsearch.0008_remove_query_and_querydailyhits_models`로 지운 뒤 복사 단계가 돈다고 보인다).
- 그래서 실제 DB를 올릴 때는 **올리기 전에 `wagtailsearch_query` 3행 · `wagtailsearch_querydailyhits` 3행을 내보냈다가, 올린 뒤 새 테이블에 다시 넣어야 한다**(notes/gap.md의 「이전 확인 안 됨」 항목). 이번에는 올리지 않았으므로 아직 하지 않았다.
- 실제 DB는 건드리지 않았다. sha256 `f69b5d0cc54fda17…` 불변(사본 시험은 저장소 밖 임시 폴더에서 했다).

## 7. 지금까지 바꾼 것 (미커밋 25건)

앱 코드·설정만 바꿨다. 테스트·기대값·`requirements/`·`.claude/`는 안 건드렸다.

| 분류 | 파일 | 한 일 |
|---|---|---|
| 임포트 이름 | `base/blocks.py` · `base/models.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` · `search/views.py` · `urls.py` | `wagtail.core.*` → `wagtail.*`, 편집 패널 → `FieldPanel`, `Query` 위치 이동 |
| 외부 패키지 | `base/wagtail_hooks.py` · `settings/base.py` | `wagtail.contrib.modeladmin` → `wagtail_modeladmin` |
| 옛 마이그레이션 8개 | `base` 0001·0002 · `blog` 0001·0003 · `breads` 0001·0003 · `locations` 0001·0003 | `wagtail.core.` → `wagtail.` 경로만 치환 |
| 새 마이그레이션 2개 | `base/migrations/0007_…` · `blog/migrations/0004_…` | `makemigrations`가 만든 것(양식 필드 · 태그 FK) |
| 아이콘 패키지 대체 | `bakerydemo/fontawesome/` 새 앱, `settings/base.py` | `wagtailfontawesome`(Wagtail 8.1에서 임포트 불가)을 같은 이름의 템플릿 태그·정적 파일을 가진 로컬 앱으로 교체. 템플릿은 안 바뀜 |
| 설정 | `settings/dev.py` | `BASE_URL` → `WAGTAILADMIN_BASE_URL`(경고 제거) |
| 예제 데이터 | `base/fixtures/bakerydemo.json` | `wagtailsearch.query*` → `wagtailsearchpromotions.*`(6행), 페이지 31개에 `"locale": 1` 추가, 권한 `permission_type` → `permission`(6행). **값은 그대로, 이름·구조만 변경** |

유저가 보는 값에 영향 있는 것: 위 「예제 데이터」 변경은 테스트 DB에만 쓰이고, 실제 DB에는 쓰이지 않는다.

## 8. 내가 직접 볼 수 없던 것 — 직접 보는 방법

| 확인 못 한 것 | 직접 보는 방법 |
|---|---|
| 브라우저로 본 실제 화면(글꼴 · 아이콘 모양 · 레이아웃) | `.\.venv312\Scripts\python.exe manage.py runserver 8040` 후 `http://127.0.0.1:8040/` 에서 메뉴 · 푸터 아이콘(GitHub · Twitter) · 빵집 목록을 원본과 나란히 본다 |
| ☰ 단추를 눌렀을 때 메뉴가 열리는 동작(JS) | 창을 좁혀 ☰를 누르고 메뉴가 펼쳐지는지 본다 |
| 관리 화면 아이콘(`fa-quote-left` · `fa-suitcase` 등)이 로컬 대체 앱으로 보이는지 | `/admin/` 로그인 후 글 편집 화면의 블록 아이콘과 왼쪽 메뉴의 Breads · People 아이콘을 본다. 이 부분은 테스트가 보지 않는다 |
| 이미지가 실제로 뜨는지(테스트 DB에는 이미지 파일이 없다) | 홈 · 빵 상세에서 사진이 나오는지 본다 |
| Bagel · Bammy가 검색에서 왜 빠지는지 | 서버를 띄우고 `http://127.0.0.1:8040/search/?q=bread` 로 직접 검색해 본다. 원본 `.venv`로도 같은 주소를 열어 비교한다 |
| 새 판에서 `production.py`(저장소·ES 설정) | 이번 범위 밖이라 안 봤다 |
| `notes/decisions.md` 대조 | 파일이 없다. 있어야 할 판단은 대화 기록 기준으로만 확인했다 |

## 9. 내가 판단할 것

1. **검색 결과 변화(Bagel · Bammy 빠짐)를 받아들일지.** 받아들이면 원본 기록(기대값)을 새로 뜨는 일이 되어 규칙(기대값 수정 금지)과 부딪힌다. 받아들이지 않으면 검색 엔진 쪽 설정을 파야 한다.
2. **실제 DB 이전 시 검색 기록 3행 · 일별 조회 3행을 내보냈다 다시 넣을지**(위 §6). 이 단계는 모든 테스트가 통과한 뒤에 하라고 하셨으므로 보류 중이다.
3. **기대값 폴더 위치.** 지금은 임시 폴더로 돌렸다. 보관할 폴더에 복사하려면 직접 실행해야 한다(내 권한 밖):
   `! New-Item -ItemType Directory -Force tests\expected | Out-Null; Copy-Item harness\golden_staging\*.json tests\expected\`
4. **commit·push.** 지금 상태(5개 실패)는 완료 조건 미충족이다. 커밋하면 원격 기록에 실패 상태가 남는다. 또 `.claude/settings.json`에 `git push` 금지 규칙이 남아 있어 나는 push하지 못한다. 지우시려면 직접 지우시거나, `! git push origin main --tags`를 직접 실행하세요.
5. **`bakerydemo/fontawesome/` 로컬 대체 앱**을 채택할지(원본 패키지를 못 쓰는 사정, 관리 화면 아이콘 영향은 §8).
6. **`notes/decisions.md`** 가 없다. 판단 기록을 거기 남기시려면 내용을 알려 주세요.
