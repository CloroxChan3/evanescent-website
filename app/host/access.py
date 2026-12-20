"""Session and authorization checks for authenticated media routes."""

from functools import wraps

from django.http import Http404
from django.shortcuts import redirect, render

from .models import Member


def error(request, template, message, **context):
    return render(request, template, {"error": message, **context}, status=400)


def protect(owner=False):
    def outer(view):
        @wraps(view)
        def guarded(request, *args, **kwargs):
            user = request.user
            member = (
                Member.objects.filter(user=user, verified_on__isnull=False).first()
                if user.is_authenticated and user.is_active
                else None
            )
            if (
                not member
                or request.session.get("member_version") != member.session_version
                or (user.is_staff and not request.session.get("owner_mfa"))
            ):
                return redirect("login")
            if owner and not user.is_staff:
                raise Http404
            request.member = member
            return view(request, *args, **kwargs)

        return guarded

    return outer
