# Discord appeals

Anyone can open the Media sign-in page and choose **Appeal a Discord ban**. Discord login uses only `identify`; it does not sign you into Media, require current guild membership, or ask for a Discord email or server list. We keep the verified Discord account ID for the application and never save the OAuth token.

The owner opens **Bot → Appeal inbox**. A verified Media member can be enrolled separately with `python manage.py enroll_appeal_reviewer <handle>` (enter their authenticator seed and code privately). This does not make them a Media administrator. Use `--remove` to revoke appeal access. An operator should provision authenticator enrollment privately, without storing seeds in commands, logs or Git. Reviewers must sign in with MFA and link their Discord identity before recording decisions.

The first eligible reviewer records a proposal if another independent reviewer is available. A different reviewer, not the issuing moderator, makes the final decision. If no independent reviewer is available, the acting reviewer must explain the fallback in the private history. For a ban without a bot case, the owner must verify the current ban in Discord before reviewing. The applicant can see the final reason after signing back in; they cannot see internal notes. This first website slice makes no Discord unban requests.

## Configuration

Set these on the Media website only when ready to stage the workflow:

- `EVANESCENT_DISCORD_GUILD_ID`: the configured server.
- `EVANESCENT_DISCORD_APPEAL_KEY`: a separate random 32-byte URL-safe key shared with the bot. Restrict this API at the proxy to the bot host or private network.
- `EVANESCENT_APPEAL_OAUTH_CLIENT_ID` and `EVANESCENT_APPEAL_OAUTH_CLIENT_SECRET`: the confidential Discord application. Register the exact redirect URL `https://img.evanescent.cool/appeal/callback/`. Never put OAuth secrets in the bot or browser.

The feature is off until configured. Use synthetic identities in staging, apply the Django migration, then exercise intake, notification failures, owner MFA, independent review and applicant status before a production approval. The bot never returns an applicant ID or statement from the notification queue. The opaque review URL is usable only by an authorized MFA reviewer. Pending appeals stay in the web inbox even when the owner cannot receive the Discord DM.

## Bot API

Use HTTPS POST JSON at `/api/discord/v1/appeals/` with the dedicated bearer key. Every request includes `guild_id`.

- `case/`: add `case_number`, `subject_id`, `issuer_id` and timezone-aware ISO `applied_at` after a ban is confirmed applied. Returns `{case_id, created}`; exact replay is safe.
- `claim/`: just `guild_id`. Returns `{notification: null}` or `{notification: {id, receipt, url, case_number}}`. The case number may be null. DM only the separately configured owner; use a generic message and the URL.
- `ack/`: add `id`, `receipt` and `outcome` (`sent`, `failed`, or `uncertain`). Returns `{recorded: true}`. Uncertain sends are not automatically retried.

## Releasing moderation and exact-case unbans

The owner opens **Bot → Moderation & Cases** on Media. Keep bot API routes under the existing loopback-only Discord proxy. Publish the dedicated `moderation/cases.css` asset through the Media static allowlist. Back up the Media database and the bot's SQLite case log before upgrading.

Set different random 43-character values for `EVANESCENT_DISCORD_APPEAL_KEY` and `EVANESCENT_DISCORD_MODERATION_KEY` in the bot and site. In the Discord Developer Portal, register the exact `https://img.evanescent.cool/appeal/callback/` redirect and enter the OAuth client secret on the server, not in chat or source control. Set `EVANESCENT_DISCORD_OWNER_ID` in the bot to the verified recipient of appeal DMs.

First review and denial never queue an unban. Final approval atomically queues one job for that same, mirrored ban. The bot must find the current Discord ban with the matching original reason and case number before removing it. A newer ban, denied permission or uncertain network result is not retried or reported as a successful unban. Cases without a matching bot record cannot be approved into an automatic unban; review those older bans manually in Discord.

Before production, verify real OAuth and owner DMs in a private test guild. Use a synthetic account to confirm a final approval removes its exact ban, but does not remove a later ban. Check that the bot has only the permissions it needs. Test cross-server alerts with two explicitly opted-in private guilds before allowing any live sharing.
