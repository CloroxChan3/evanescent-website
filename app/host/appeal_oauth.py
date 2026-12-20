"""Discord identity for applicants; never creates a Media login."""

import json
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from django.conf import settings
from django.urls import reverse

from .discord_bridge import discord_id

AUTHORIZE = "https://discord.com/oauth2/authorize"
TOKEN = "https://discord.com/api/v10/oauth2/token"
PROFILE = "https://discord.com/api/v10/users/@me"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def callback_url():
    return settings.ORIGIN + reverse("appeal_callback")


def authorize_url(state):
    return (
        AUTHORIZE
        + "?"
        + urlencode(
            {
                "client_id": settings.APPEAL_OAUTH_CLIENT_ID,
                "response_type": "code",
                "redirect_uri": callback_url(),
                "scope": "identify",
                "state": state,
            }
        )
    )


def fetch_json(request):
    with build_opener(NoRedirect).open(request, timeout=6) as response:
        body = response.read(16_385)
    if len(body) > 16_384:
        raise ValueError("Unexpected Discord response.")
    data = json.loads(body)
    if not isinstance(data, dict):
        raise ValueError("Unexpected Discord response.")
    return data


def identify(code):
    token = fetch_json(
        Request(
            TOKEN,
            data=urlencode(
                {
                    "client_id": settings.APPEAL_OAUTH_CLIENT_ID,
                    "client_secret": settings.APPEAL_OAUTH_CLIENT_SECRET,
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": callback_url(),
                }
            ).encode("ascii"),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
    )
    access = token.get("access_token")
    if (
        set(str(token.get("scope", "")).split()) != {"identify"}
        or not isinstance(access, str)
        or not 1 <= len(access) <= 512
        or not access.isascii()
        or not access.isprintable()
        or any(c.isspace() for c in access)
    ):
        raise ValueError("Unexpected Discord token.")
    profile = fetch_json(Request(PROFILE, headers={"Authorization": f"Bearer {access}"}))
    subject = discord_id(profile.get("id"))
    if not subject:
        raise ValueError("Discord identity unavailable.")
    return subject


ERRORS = (ValueError, OSError, URLError)
