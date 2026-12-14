# fontawesome (로컬 대체 앱)

옛 패키지 `wagtailfontawesome` 1.2.1이 Wagtail 8.1에서 임포트되지 않아(`wagtail.core.hooks` · `pkg_resources`) 같은 일을 하는 작은 앱으로 바꿨다.

- 템플릿 태그 `{% load wagtailfontawesome %}{% fontawesome_css %}`와 정적 파일 경로(`wagtailfontawesome/css/…`)는 그대로라 템플릿은 바뀌지 않았다.
- 관리 화면 아이콘 CSS는 `wagtail_hooks.py`가 같은 이름의 훅(`insert_global_admin_css`)으로 넣는다.
- `static/wagtailfontawesome/`는 `wagtailfontawesome` 1.2.1(MIT)에 들어 있던 Font Awesome 4.7.0 파일이다. 글꼴은 SIL OFL 1.1, CSS는 MIT 라이선스(http://fontawesome.io/license).
