from django import template
from django.templatetags.static import static
from django.utils.html import format_html

register = template.Library()


@register.simple_tag
def fontawesome_css():
    """
    Font Awesome 스타일시트 링크. 템플릿(`{% load wagtailfontawesome %}`)은 그대로 쓴다.
    """
    return format_html(
        '<link rel="stylesheet" href="{}">',
        static('wagtailfontawesome/css/fontawesome.css'),
    )
