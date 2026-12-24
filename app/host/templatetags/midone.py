"""Render Midone UI registry primitives in Django's server-rendered panels."""

import json
from pathlib import Path

from django import forms, template
from django.utils.html import format_html_join

from .shadcn import component_attrs as shadcn_attrs

register = template.Library()
COMPONENTS = json.loads(
    (Path(__file__).resolve().parents[1] / "ui" / "midone-components.json").read_text()
)


def component_attrs(name, extra_class=""):
    """Return a fresh attribute mapping, with optional panel layout classes."""
    if name == "card" or name.startswith("card-"):
        return shadcn_attrs(name, extra_class)
    attrs = COMPONENTS[name].copy()
    if extra_class:
        attrs["class"] += " " + extra_class
    return attrs


@register.simple_tag
def ui_attrs(name, extra_class=""):
    """Emit safely escaped attributes from the local component registry."""
    return format_html_join(" ", '{}="{}"', component_attrs(name, extra_class).items())


@register.simple_tag
def ui_field(field):
    """Use the appropriate control styling without changing the Django widget."""
    name = "textarea" if isinstance(field.field.widget, forms.Textarea) else "input"
    return field.as_widget(attrs=component_attrs(name))


@register.simple_tag
def ui_label(field):
    """Keep the original field's accessible label and identifier."""
    return field.label_tag(attrs=component_attrs("label"))
