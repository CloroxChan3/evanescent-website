# Evanescent Media

Invite-only screenshot hosting at img.evanescent.cool. This Django application is independent of the React homepage, with server-rendered templates and no third-party JavaScript on member or owner pages.

## Local development

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock -r requirements-dev.txt
SHAREX_STATE="$(mktemp -d)" .venv/bin/python manage.py test host
.venv/bin/ruff check host manage.py
.venv/bin/ruff format --check host manage.py
```

Local mode uses test-only secrets, local storage, and in-memory email; it must never be deployed. Production requires external environment secrets and a dedicated private state directory. Never copy the production database, vault, credentials, or TOTP enrollment material into a source checkout.

## Modules

- `account_views.py`: invitation redemption, login, email verification and session creation.
- `preference_views.py`: per-member embed preferences, verified email changes, password-reset cooldown.
- `access.py`: verified-account and owner-MFA authorization.
- `device_views.py`: issue and revoke ShareX device credentials.
- `upload_views.py`: validate and re-encode images, enforce quotas, and store private files.
- `media_views.py`: member library, private downloads, sharing and deletion.
- `owner_views.py`: member management, invitation capacity and audited owner actions.
- `quota.py`: central storage accounting and slot queries.
- `security.py`: HMAC token digests, rate limits and response headers.
- `models.py`: persistence; migrations are separate and immutable.
- `views.py` and `urls.py`: the public route contract.

## Policy

- Up to 15 invited members, 1 GB each; separate 2 GB owner allocation (17 GB maximum).
- Upload keys are per-device, revocable, and stored as HMAC digests; no cookie-authenticated uploads.
- New uploads are private until shared; share links are revocable, and deletions require confirmation.
- Invites are email-bound, single-use, and expire after 48 hours.
- Argon2 passwords, verified email, owner TOTP with replay protection, CSRF protection, and security headers.
- Password reset emails have a rolling five-minute cooldown across IP addresses; reset tokens expire after 30 minutes.
- New registration email addresses require the current password, a single-use verification token (30 minutes), and the authenticated account. Confirming the change invalidates web sessions, preserves media and device keys, and notifies the old address.
- Each member can change their own shared-image title, site label, description, alt text, and accent color. The real image and link remain fixed; metadata is escaped and private images do not expose public embed metadata.
- JPEG, PNG, WebP and single-frame GIF only, at most 10 MiB; decoded/re-encoded to remove metadata. No uploaded executable content.
- Owner private-file inspections and deletions require a recorded reason.
- Legacy links remain read-only; legacy uploads remain disabled.

## Deployment

Use an isolated state directory for tests and run `manage.py makemigrations --check --dry-run` before releasing changes. Copy code and templates only. Back up the previous revision; collect or copy the approved static files; gracefully restart the unprivileged service; verify HTTPS, login, signup, password reset, private authorization and the legacy route. Preserve the production state directory, vault, secrets, and existing nginx proxy configuration. Roll back the code if any smoke check fails. Do not use production SMTP in automated tests.

## Shared shadcn/ui primitives

The homepage project contains the actual official shadcn New York Radix
components and a build-time React rendering script. It generates the component
attribute manifest in `host/ui/components.json` and the Tailwind stylesheet
`static/shadcn.css`. Django's `shadcn` template tags render those generated
attributes on semantic HTML and Django form widgets. Native forms, checkboxes
and progress elements work without JavaScript or a loosened CSP. Site-specific
layout and animated decor stay in `static/site.css`.

The visual system uses the same ink theme as the homepage, with generated
CardHeader, CardTitle, CardDescription, Badge, Button, Input, Label and
Alert registry attributes. Native HTML progress and details are intentional;
they keep the media host usable with scripts disabled and strict CSP intact.
See the site notes in the homepage project for the design audit.
