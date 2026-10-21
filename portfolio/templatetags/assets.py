import hashlib
import os
from functools import lru_cache

from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()


@lru_cache(maxsize=None)
def _digest(path, mtime):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:10]


@register.simple_tag
def versioned_static(name):
    """Static URL with a content hash, so browsers fetch the file again after it changes.

    Static files are served without a collectstatic manifest, so their URLs
    never change on their own and a stale copy can stay cached.
    """
    url = static(name)
    path = finders.find(name)
    if not path:
        return url
    return f"{url}?v={_digest(path, os.path.getmtime(path))}"
