# 지킬 기능 — 한 줄이 테스트 하나

- 근거: `notes/request.md`의 「유지할 기능」 8줄을 화면 · API 단위로 나눴다. 번호는 `tests/snapshots.py`의 확인 항목 · `tests/test_features.py`의 테스트와 같다.
- 지키는 것은 「옳은 동작」이 아니라 「지금(2022 원본) 동작」이다. 원본의 버그도 지키고 ⚠로 표시한다(테스트 이름 끝에 `_orig_bug`).
- 줄 끝 `→` 뒤의 값은 2022 원본(태그 `legacy-start` · 원본 `.venv`)이 실제로 낸 출력에서 옮겼다. 전체 값은 기대값 파일에 있다.
- 기대값은 이 파일이 아니라 원본 출력(`harness/capture_golden.py`)에서만 만든다. 둘이 다르면 원본 출력이 맞고 이 파일을 고친다.
- ★ = `notes/problems.md`가 「깨질 수 있음」으로 올린 기능.
- 시각은 2022-04-13(수) 10:00으로 고정해서 본다. 화면 읽기는 사용자가 보는 글 · 순서 · 링크만 쓴다.

## 메뉴
- K1-1 홈의 위 메뉴: 항목 글 · 링크 · 순서 → Breads `/breads/` · Locations `/locations/` · Blog `/blog/` · Gallery `/gallery/` · Contact Us `/contact-us/` · About `/about/`
- K1-2 모든 화면에서 메뉴가 홈과 같다 → 확인한 12개 화면(홈 · 소개 · 블로그 · 글 · 태그 · 빵 · 빵 상세 · 매장 · 매장 상세 · 문의 · 갤러리 · 검색)이 모두 같다
- K1-3 메뉴 링크와 로고 링크를 열면 열린다 → 7개(로고 `/` 포함) 모두 200
- K1-4 ☰ 단추가 메뉴 영역을 가리킨다 → 단추 이름 「Mobile menu」, 가리키는 곳 `#main-navigation`, 그 자리가 화면에 있다
- K1-5 홈 본문의 글과 링크 → 「Welcome to the Wagtail Bakery!」, 추천 구역에서 빵 · 블로그 · 매장으로 가는 링크

## 블로그
- K2-1 글 목록은 날짜 내림차순이고 목록 위에 태그가 보인다 → 글 6개: The Great Icelandic Baking Show(2019-03-21) · Desserts with Benefits(02-24) · Bread and Circuses(02-14) · The Joy of (Baking) Soda(02-08) · The Greatest Thing Since Sliced Bread(02-02) · Tracking Wild Yeast(01-12). 위 태그는 글에 달린 8개만 가나다순: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast
- K2-2 태그를 누르면 그 태그의 글만 남는다 → 태그 13개 전부 200, 「Viewing all blog posts by 태그」 문구. 예) yeast → Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda …
- K2-3 ⚠ 글의 태그 링크가 `/`로 끝나지 않는다(`/blog/tags/yeast`). 눌러도 301로 `/blog/tags/yeast/`에 도착해 열린다
- K2-4 없는 태그 · 태그 없는 주소는 목록으로 돌아간다 → `/blog/tags/nope/` · `/blog/tags/` → 302로 `/blog/`, 문구 `There are no blog posts tagged with "nope"`(앞의 것만)
- K2-5 글 화면: 소개 · 날짜 · 글쓴이 · 본문 · 태그 → 글 6개 모두 열린다

## 빵
- K3-1 빵 목록은 최근 공개순이고 빵마다 원산지(Origin)와 종류(Type)가 보인다 → 11개: Bolani(Afghanistan · Flatbread) · Black bread(Scandinavia · Rye bread) · Bhakri · Bazin · Bammy · Baguette(France · Yeast bread) · Bagel · Arepa · Appam · Anpan(Japan · Sweet bun) · Anadama(United States (New England) · Yeast bread)
- K3-2 쪽 번호가 범위 밖이거나 숫자가 아니어도 → `?page=1` · `2` · `0` · `abc` · `-1` 모두 200, 같은 한 쪽(「previous 1 (current) next」)
- K3-3 빵 상세에 원산지 · 종류 · 재료가 보인다 → 11개 모두 열린다. 예) Anadama: Origin United States (New England), Type Yeast bread

## 매장
- K4-1 매장 목록은 이름순이고 링크가 열린다 → Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik. ⚠ 주소와 이름이 어긋난다: `/locations/new-york/` = Hof, `/locations/london/` = Vik, `/locations/wellington/` = Selfoss
- K4-2 매장 상세: 영업시간 줄 · 주소 · 소개 → 예) Reykjavik: 월 9–18 · 화 9–20 · 수 6–18 · 목 9–22 · 금 9–18 · 토 9–13 · 일 Closed, 주소 Laugavegur 36, 101 Reykjavík, Iceland
- K4-3 ★ 영업 상태 문구는 요일 · 시각에 따라 바뀐다 → 시작 시각과 끝 시각 모두 「영업 중」(예: Hof 월 08:00 · 18:00 영업 중, 07:59 · 18:01 닫힘). ⚠ 6개 매장 모두 화요일 · 목요일은 영업시간 안이어도 항상 「닫힘」이다

## 검색
- K5-1 검색하면 맞는 글 · 빵 · 매장이 나온다 → 예) `bread`: Bread Bagel · Bread Black bread · Blog post: Bread and Circuses … / `chocolate`: Location 6곳 다음 Blog post: Desserts with Benefits / `ICELANDIC`(대소문자 무관): The Great Icelandic Baking Show. ⚠ 빵 라벨만 `Bread`(콜론 없음). ⚠ `circus` · `london`은 결과 없음
- K5-2 질의가 없거나 비었거나 결과가 없을 때 → `You didn’t search for anything!` · `No results found`. ⚠ 공백만 넣은 검색(`?q=%20%20`)은 500 오류(AttributeError)
- K5-3 머리말 검색창이 가는 `/search?q=…` → 301로 `/search/?q=…`에 가서 결과가 나온다
- K5-4 검색하면 검색어 기록이 남는다 → 시작 chocolate 2 · london 1 · circus 1, `london`(대소문자 · 끝 공백 무시) 2번 · `bread` 2번 · `newterm` 1번 검색 뒤 bread 2 · chocolate 2 · circus 1 · london 3 · newterm 1

## 문의
- K6-1 문의 폼 → 5칸: Subject(한 줄, 필수) · Your Name(한 줄, 필수) · Your Email(이메일, 필수, 기본값 `you@example.com`) · Purpose(Comment · Question · Feedback 중 선택) · Body(여러 줄, 필수)
- K6-2 문의를 보내면 감사 화면이 뜬다 → 문구 `Thanks! We've received your message and will get back to you shortly.`, 저장된 문의 1건 → 2건, 메일 1통(제목 `Contact message from Wagtail Demo site`, 받는이 `us@example.com`, 보낸이 `you@example.com`)
- K6-3 빈 칸으로 보내면 저장되지 않고 폼이 다시 뜬다 → 문의 1건 그대로, 메일 0통. ⚠ 칸별 오류 문구는 없고 폼 위에 `This field is required.` 한 줄만 뜬다
- K6-4 잘못된 이메일 · 목록에 없는 목적 값 · 한 칸만 채움 → 모두 저장 안 됨, 메일 0통. ⚠ 오류 문구가 하나도 뜨지 않고 폼만 다시 보인다(쓴 본문은 그대로 남는다)

## 외부 연동 API
- K7-1 ★ `/api/v2/pages/` → 200, 전체 30개 중 20개(기본 한도). 항목은 `id` · `title` · `meta`(type · detail_url · html_url · slug · first_published_at · locale)뿐이다
- K7-2 ★ `type` · `limit` · `offset` · `order` · `child_of` · `search` 조합 → 블로그 6 · 빵 11(offset 2, limit 3 → Appam · Arepa · Bagel) · 매장 6(제목순 Akranes · Hof · Höfn …) · 문의 1 · `search=bread` 6
- K7-3 ★ 페이지 상세 `/api/v2/pages/<번호>/` → 10개(홈 60 · 블로그 글 62 · 빵 34 · 매장 64 · 문의 69 · 갤러리 70 · 소개 76 · 블로그 61 · 빵 3 · 매장 63) 기본 필드만
- K7-4 ★ 오류 응답 → 없는 번호 404 `No Page matches the given query.` · `?fields=introduction` 400 `unknown fields: introduction` · `limit=1000` 400 `limit cannot be higher than 20` · 없는 type 400 `type doesn't exist` · 모르는 order 400 · `offset=-1` 400 · `limit=abc` 400

## 데이터
- K8-1 ★ 페이지 트리 → 31개(뿌리 포함, 모두 공개), 메뉴에 나오는 것 6개, 빵 11 · 매장 6 · 블로그 글 6 · 그 밖의 종류별 1개
- K8-2 ★ 이미지 → 37개, 컬렉션 BreadPage Images 13 · Bakeries 11 · Other 7 · Root 6
- K8-3 ★ 그 밖의 데이터 → 사람 4 · 태그 13 · 나라 25 · 빵 종류 18 · 재료 5 · 푸터 문구 1 · 사이트 1(`127.0.0.1:8000`, 기본, 뿌리 페이지 「Welcome to the Wagtail Bakery!」) · 그룹 2(Moderators · Editors) · 사용자 1 · 문의 1 · 검색 기록 3 · 컬렉션 4
- K8-4 ★ 공개 페이지가 모두 열린다 → 30개 모두 200

## 이 파일이 못 지키는 것
- 실제 DB(`bakerydemodb`)가 올린 뒤에도 그대로인지는 이 테스트가 보지 않는다. 테스트 DB에는 예제 데이터를 새로 넣기 때문이다. 그 확인은 `harness/CONTRACT.md` 완료 기준 C7 · C8이 맡는다.
- 이미지 파일의 화면 표시(크기 조정 결과)와 ☰ 단추를 눌렀을 때 메뉴가 펼쳐지는 동작(JavaScript)은 보지 않는다. 테스트 DB에는 이미지 파일이 없다(행만 있다).
- `/api/v2/images/` · `/api/v2/documents/` 응답은 요청 범위(`/api/v2/pages/`) 밖이라 보지 않는다.
- 관리 화면(`/admin/`)은 요청 범위(유저 화면 · 외부 연동 API) 밖이라 보지 않는다.
