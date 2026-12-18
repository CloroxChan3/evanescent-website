# Moderation & Cases

The owner opens **Discord bot → Moderation & Cases** in Evanescent Media.
The dashboard is available only to the verified staff session with MFA. Search
and pagination use CSRF-protected form posts, so case reasons used as search
terms do not appear in URLs. The Discord bot is the source of truth for case
number, subject, actor, action, reason and status.

Set a separate `EVANESCENT_DISCORD_MODERATION_KEY` on both services and use the
configured `EVANESCENT_DISCORD_GUILD_ID`. Generate the key independently rather
than reusing a membership, publishing or configuration key. Collect Django
static files and migrate before opening the new dashboard. Leave the key unset
if the integration should stay off.

## Bot requests

POST JSON with `Authorization: Bearer …` to
`/api/discord/v1/moderation/{record,claim,ack}/`. Every request includes the exact
configured `guild_id` as a string. IDs from Discord are strings; case numbers
and job IDs are positive JSON integers.

* `record`: supply `guild_id`, `number`, `subject_id`, `actor_id`, `action`
  (`warn`, `kick`, `ban`), `status` (`pending`, `applied`, `failed`,
  `unverified`), `reason`, `created_at` (timezone-aware ISO-8601) and
  `revision` (non-negative integer). Replaying the same snapshot is safe;
  revisions cannot change the case identity or rewrite a definitive outcome.
* `claim`: supply `guild_id` only. A successful response is
  `{"job":null}` or `{"job":{"id":1,"receipt":"…","number":2,"subject_id":"…"}}`.
  Treat each claim as permission for one bounded attempt on that exact ban.
  Before acting, independently verify the current Discord ban is from the
  claimed case. An owner decision alone is not proof that the ban still matches.
* `ack`: supply `guild_id`, `id`, `receipt` and `outcome` as `sent`,
  `failed`, `stale` or `uncertain`. Identical acknowledgments can be replayed;
  the Discord action itself cannot. Unacknowledged claims become uncertain
  after ten minutes, with no automatic retry. If the result is uncertain,
  check the member's current status in Discord before taking further action.

Only an explicitly confirmed applied ban can be queued manually. A newer
active or unresolved ban supersedes older cases. A unique record per case
prevents duplicate owner submissions from repeating an unban.
