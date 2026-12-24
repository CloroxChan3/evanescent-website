# Evanescent Media

Media is the invite-only screenshot host at [img.evanescent.cool](https://img.evanescent.cool/). It runs on Django, separate from the React homepage. Member and owner pages don’t load third-party JavaScript.

## Local development

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock -r requirements-dev.txt
SHAREX_STATE="$(mktemp -d)" .venv/bin/python manage.py test host
.venv/bin/ruff check host manage.py
.venv/bin/ruff format --check host manage.py
```

Local mode uses test secrets, local storage, and in-memory email. Don’t deploy it. Production uses its own secrets and private storage.

Sign-in still submits the native form. A nonce allows the login page's inline
status script; it only describes the browser waiting and does not change auth.
Other pages keep the default no-script policy. Sign-in also works without JS.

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

## How accounts and uploads work

- Up to 15 invited members get 1 GB each. The owner gets a separate 2 GB, for 17 GB total.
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

Test in a separate state directory and run `manage.py makemigrations --check --dry-run` before release. Back up the previous revision, update the approved code, templates and static files, and gracefully restart the service. Check HTTPS, login, signup, password reset, private access, and legacy links. Keep production storage, secrets and nginx configuration in place. Roll back if a smoke check fails. Never send real email from automated tests.

## Shared shadcn/ui primitives

The homepage project contains the actual official shadcn New York Radix
components and a build-time React rendering script. It generates the component
attribute manifest in `host/ui/components.json` and the Tailwind stylesheet
`static/shadcn.css`. Django's `shadcn` template tags render those generated
attributes on semantic HTML and Django form widgets. Native forms, checkboxes
and progress elements work without JavaScript or a loosened CSP. Site-specific
layout and animated decor stay in `static/site.css`.

Media uses the same dark theme as the homepage. Native progress and disclosure controls keep the dashboard usable without scripts.

## Dashboard components

The authenticated Media, owner, Blog editor and Discord panels keep the
shadcn card shell. Buttons, fields, badges, alert styling, native selects and
navigation use the Midone UI 0.2.4 HTML registry classes. See
[Midone UI](https://midone-ui.com/components/) and the
[MIT license](ui-build/MIDONE-LICENSE.md).

I kept the dashboard navigation as ordinary links to Django routes, so the
active tab matches the current section and works without JavaScript. Discord
module switches use the Midone markup with a native checkbox and CSS for
checked/focus states. Changes are submitted only when the owner saves the form.
Destructive confirmations still use explicit checkboxes.

The checked-in stylesheet is built locally, with no CDN or runtime dependency.
To rebuild it after editing components or templates:

```sh
cd app/ui-build
npm ci
npm run build
```

The original shadcn registry and the new Midone attribute registry are separate.
The `midone` template tag delegates card components to the existing shadcn
tag implementation. The dashboard CSS is loaded only for authenticated Media
pages. No permission checks, API routes, data models, or CSP policy need to
change for the new controls.
