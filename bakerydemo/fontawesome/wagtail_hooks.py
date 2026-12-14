from django.templatetags.static import static
from django.utils.html import format_html

from wagtail import hooks


@hooks.register('insert_global_admin_css')
def import_wagtailfontawesome_stylesheet():
    # 관리 화면의 블록 · 메뉴 아이콘(fa-quote-left 등)에 쓴다.
    return format_html(
        '<link rel="stylesheet" href="{}">',
        static('wagtailfontawesome/css/wagtailfontawesome.css'),
    )
