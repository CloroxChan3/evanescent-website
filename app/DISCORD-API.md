# Discord API

The [Evanescent bot](https://github.com/CloroxChan3/Evanescent-bot) talks to Media through `/api/discord/v1/`. The public Blog host does not expose these routes. The API is off until you set a guild ID and two separate 32-byte URL-safe API keys in the Media environment.

- The member key handles account linking and private storage lookups. A linked owner can see member usage, choose a blog channel, and request an account action. Treat this key like a login credential: the API trusts the bot to identify the Discord user.
- The publisher key claims and confirms blog announcements. It cannot view member data or approve account actions.

Before production, restrict these routes at the proxy to the bot's host or private network. Keep the two API keys and the Discord bot token out of source, screenshots, and logs. Give the bot only View Channel, Send Messages, and Embed Links in the announcement channel.

## Owner actions

Set `EVANESCENT_DISCORD_OWNER_ID` to the same verified Discord user ID in both services. Missing configuration disables Discord owner commands without disabling member linking or personal storage. A matching ID does not replace the verified Media account link or the email confirmation for owner account actions.

The site sends an eight-digit code to the owner's verified Media email using its configured no-reply sender. A code expires after five minutes, stops working after five wrong guesses, and applies to one operation and target. The bot returns new invite links in a private reply; it does not contact the invitee.

Suspension cuts off sign-in and upload keys. Deletion also turns off member-owned public share links. The account and private files stay recoverable for 30 days. A restore brings back account access, not old keys or public links. After 30 days, run `python manage.py purge_deleted_members --apply` from a daily job on the Media host. It checks the date, account state, and owner status again before removing data. Without `--apply`, it lists a count and does not delete. Backups follow their own retention schedule.

## Verify before release

Use synthetic accounts and development email. Run `python manage.py test host` and `python manage.py makemigrations --check --dry-run` in `app/`. Test one private Discord server, a channel with permission and one without, a real no-reply email, and the purge command against a copied test database. Back up the database and vault, then stage the migration, bot service and purge job before asking for a production GO.

## Bot settings

Sign in to Media as the owner with MFA and open **Bot** from the administration navigation (`/admin/bot/`). Add a third independent secret, `EVANESCENT_DISCORD_CONFIG_KEY`, to both services. The bot uses it only for configuration reads. Modules are off by default and expire if the bot cannot refresh its configuration. The dashboard's sync indicator is not a full health check.

The bot control panel remains on the authenticated Media host; the public homepage already links to Media. Keep config and other Discord API routes restricted to the bot host at the production proxy. Test permissions, required privileged intents, and each module in a private guild before rollout. Refer to the separate bot repository's README for the module permissions and setup.
