# bakerydemo — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드

레거시 Wagtail 빵집 데모(2022년판)를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다. 올린 뒤에도 지킬 기능은 `notes/request.md`의 「유지할 기능」대로다. 막는 문제와 확인 방법은 `notes/problems.md`에 있다.

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 메모: 요청 · 차이 분석 · 문제 기록 | 묻지 않고 쓴다 |
| `tests/expected/` | 테스트 기대값 | 고치지 않는다 |
| `requirements/` | 의존성 목록 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 이 저장소 루트에서 실행한다(Windows PowerShell 표기).

| 하는 일 | 명령 |
|---|---|
| 앱 Python | `.\.venv\Scripts\python.exe` |
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |

## 공통 규칙

- 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 한 번에 올린다. 중간 판을 거치지 않는다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 멈춘 이유를 보고한다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 근거가 있는 표(구분 | 항목 | 결과 | 근거 — 파일:줄 또는 명령 출력)
3. 내가 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
