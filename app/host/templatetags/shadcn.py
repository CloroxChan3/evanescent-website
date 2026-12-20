"""Server-render the real shadcn registry primitive attributes, without hydration."""

import json
from html import unescape
from pathlib import Path

from django import template
from django.utils.html import format_html_join

register = template.Library()
COMPONENTS = json.loads(
    (Path(__file__).resolve().parents[1] / "ui" / "components.json").read_text()
)


def component_attrs(name, extra_class=""):
    values = {key: unescape(value) for key, value in COMPONENTS[name].items()}
    if extra_class:
        values["class"] += " " + extra_class
    return values


@register.simple_tag
def ui_attrs(name, extra_class=""):
    return format_html_join(" ", '{}="{}"', component_attrs(name, extra_class).items())


@register.simple_tag
def ui_field(field):
    return field.as_widget(attrs=component_attrs("input"))


@register.simple_tag
def ui_label(field):
    return field.label_tag(attrs=component_attrs("label"))
