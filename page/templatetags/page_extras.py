from django import template

register = template.Library()


@register.filter
def commify(value):
    """جداکننده هزارگان فارسی: 980000 → 980,000"""
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return value
