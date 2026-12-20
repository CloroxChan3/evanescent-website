from django import template

register = template.Library()


@register.filter
def decimal_size(value):
    value = int(value)
    for scale, label in [(1_000_000_000, "GB"), (1_000_000, "MB"), (1_000, "KB")]:
        if value >= scale:
            return f"{value / scale:.2f}".rstrip("0").rstrip(".") + " " + label
    return f"{value} B"
