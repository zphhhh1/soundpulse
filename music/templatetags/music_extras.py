from django import template

register = template.Library()


@register.filter
def stars(value):
    try:
        full = int(round(float(value)))
    except (TypeError, ValueError):
        return ""
    full = max(0, min(5, full))
    return "★" * full + "☆" * (5 - full)


@register.filter
def compact(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return value
    if number >= 1_000_000:
        return f"{number / 1_000_000:.1f}M"
    if number >= 1_000:
        return f"{number / 1_000:.1f}K"
    return str(number)
