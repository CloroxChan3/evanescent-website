# Discord API

The [Evanescent bot](https://github.com/CloroxChan3/Evanescent-bot) talks to Media through `/api/discord/v1/`. The public Blog host does not expose these routes. Member linking and blog publishing are off until you set a guild ID and separate 32-byte URL-safe member and publisher API keys in the Media environment. Owner commands require an additional, independently generated owner API key.

- The member key only handles account linking and personal storage lookups at `/api/discord/v1/member/`. Treat this key like a login credential: the API trusts the bot to identify the Discord user.
- The owner key authorizes owner storage overview, destination changes, and owner account action request/confirmation at `/api/discord/v1/owner/`. It is distinct from every other service key. The old member owner actions return an access denial; there is no fallback.
- The publisher key claims and confirms blog announcements. It cannot view member data or approve account actions.

Before production, restrict these routes at the proxy to the bot's host or private network. Keep all API keys and the Discord bot token out of source, screenshots, and logs. Give the bot only View Channel, Send Messages, and Embed Links in the announcement channel.

## Owner actions

Set `EVANESCENT_DISCORD_OWNER_ID` and a fresh independent `EVANESCENT_DISCORD_OWNER_KEY` in both services. Missing either disables Discord owner API commands without disabling member linking or personal storage. A matching ID does not replace the verified Media account link or the email confirmation for owner account actions.

The site sends an eight-digit code to the owner's verified Media email using its configured no-reply sender. A code expires after five minutes, stops working after five wrong guesses, and applies to one operation and target. The bot returns new invite links in a private reply; it does not contact the invitee.

Suspension cuts off sign-in and upload keys. Deletion also turns off member-owned public share links. The account and private files stay recoverable for 30 days. A restore brings back account access, not old keys or public links. After 30 days, run `python manage.py purge_deleted_members --apply` from a daily job on the Media host. The job also retries queued individual vault removals. Individual media deletion hides links at commit and retains account, pool and total storage charges until unlink succeeds. The account-purge job rechecks the recovery date, account state and owner status before removing an account, and prunes expired rate/cooldown records only. To drain only queued vault files without purging accounts or pruning rate records, run `python manage.py retry_vault_removals --apply` from the verified service account. Both commands list counts without `--apply` and make no changes. Backups follow their own retention schedule.

## Verify before release

Use synthetic accounts and development email. Run `python manage.py test host` and `python manage.py makemigrations --check --dry-run` in `app/`. Test one private Discord server, a channel with permission and one without, a real no-reply email, and the purge command against a copied test database. Back up the database and vault, then stage the migration, bot service and purge job before asking for a production GO.

## Bot settings

Sign in to Media as the owner with MFA and open **Bot** from the administration navigation (`/admin/bot/`). Add another independent secret, `EVANESCENT_DISCORD_CONFIG_KEY`, to both services. The bot uses it only for configuration reads. Modules are off by default and expire if the bot cannot refresh its configuration. The dashboard's sync indicator is not a full health check.

The bot control panel remains on the authenticated Media host; the public homepage already links to Media. Keep config and other Discord API routes restricted to the bot host at the production proxy. Test permissions, required privileged intents, and each module in a private guild before rollout. Refer to the separate bot repository's README for the module permissions and setup.

## Coordinated security migration

Keep the bot and Media web service paired for this change. In isolated staging,
migrate the database with synthetic files and rehearse a paired database/vault
restore. Review the queue count, then run the retry-only command; historical
deleted rows are queued so a previous disk error cannot leave uncharged data.
Already absent blobs clear through idempotent unlink. Historical tombstones can temporarily increase charged quota until the previewed retry-only cleanup completes; schedule this in a maintenance window to avoid unexpected upload lockout. Malformed names are never read or unlinked; disk failures and invalid removal records remain charged and their record IDs are logged for operator remediation. The operator must verify the associated database record and actual safe vault path against the paired backup before any manual repair; never bypass path validation or delete outside the vault. Do not reverse the
migration as a shortcut to clearing a queue.

Before a production GO, verify the new owner API prefix receives exactly the
existing bot-host/private-network proxy restriction and that legacy member
owner-action paths deny requests. Generate the independent owner key directly
in the server's protected configuration; never paste it in source or chat.
All six configured member, owner, publisher, configuration, appeal and moderation service keys must be pairwise distinct; duplicate or invalid credentials fail closed. A compromised owner key together with the configured owner identity can still view aggregate usage and change the blog destination by design, so keep it restricted to the bot host and rotate if exposed. Account actions still require the existing email code. Apply database migration and Media
code, configure and restart the compatible bot, then check member linking,
owner action with confirmation, publishing, moderation sync and queued cleanup.
During transition owner commands may be briefly unavailable, never use a
member-key fallback. Keep a verified backup and rollback plan. If rollback to an
older web version is necessary, block all legacy owner-action routes at the
proxy before rollback and preserve the queued files/records and backup state.
Never restore a database without its corresponding vault.


## Sign-in and verification protection

The 12-attempt account and five-attempt authenticator-code budgets use strict
sliding 15-minute windows, alongside the existing per-IP limits. The initial
password-only owner prompt uses the login budget, not the code budget.
Retry-After reflects the next eligible slot; rejected attempts do not extend
the window. Full successful authentication clears earlier attempts only, not
concurrent newer requests. Unknown identifiers receive the same generic form
and limiter behavior. A sustained distributed attack against a known
identifier can temporarily prevent its legitimate owner from signing in;
there is intentionally no unprotected bypass. Treat recurring lockout as an
availability/security incident, verify the recovery path before deployment,
and use the owner's existing verified recovery/admin process rather than
disabling throttling. Expired attempt/cooldown records are pruned by daily
maintenance. Verification sends share one 60-second account cooldown,
including initial signup; an SMTP failure still reserves it to avoid a
mail-flood retry storm, with a generic response and normal retry after expiry.

In staging, also run `python scripts/rehearse_attempt_concurrency.py` from
`app/` for actual parallel synthetic HTTP requests against isolated SQLite.
