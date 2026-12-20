# How the site works

I keep the homepage, Media, and Blog separate where it matters. The homepage can ship as static files. Media and the Blog editor share an owner login, but the public Blog host only serves published posts. The Discord bot has its own repository and connects to a small set of Media endpoints.

## Homepage

- `App` puts the page together. `IntroSection`, `SiteHeader`, `SocialSection`, and `SiteFooter` own the content and navigation. `LightningBackground` supplies the blue motion and reads the radio's current energy. It still moves when the player is quiet and follows the device's reduced-motion setting.
- `selectFeaturedClips` picks six clips and saves the remaining rotation in browser storage. `rotateClips` consumes that list before shuffling a new one. `ClipCard` opens the existing Medal dialog and removes its player before sending the close event. The shimmer is CSS, not a second video or a new click handler.
- `RadioEngine` is the one owner of audio playback. `start` and `retryOnGesture` try playback only where the browser allows it. `suspendForClip` remembers whether the track was playing; `resumeAfterClip` stays paused if the listener had paused it or another tab took over. `dispose` removes the engine's listeners. `useRadio` connects it to the React player; `useAudioController` supplies the player actions and `SpectrumVisualizer` draws the bars. I keep the audio files out of Git.

## Media and accounts

- `signup` checks the email-bound invite before creating the account. `verify_email` records confirmation when the verification form is submitted. `login_view` checks credentials, then checks the authenticator code for owners and appeal reviewers. The button script only describes the browser's wait. It does not send the password itself, report fake security steps, or delay the redirect.
- `protect` checks the account and session on every protected request. Owner actions also require owner MFA. `request_email_change` starts verification; `confirm_email_change` applies it and invalidates old sessions. Password reset has its own cooldown and does not reveal whether an account exists.
- `issue_key` makes a ShareX device config; `revoke_key` stops that device from uploading. `upload_api` checks the key and storage limits, then `sanitized` decodes and re-encodes the file. `gallery` and `owned` keep private files scoped to their owner. `share` creates a share link; `unshare` turns it off. `remove` requires confirmation and removes the file from the library.
- `owner` shows usage, invites, members, and the audit log. `manage_member` changes caps or access and can revoke keys. `inspect_file` and `admin_remove` require a reason; the latter also requires explicit confirmation. The scheduled purge only works on accounts already marked for removal and past the retention cutoff.

## Discord and moderation

- `dashboard` validates configuration and records the save. `config_api` records when a valid request asks for it. A save and a configuration request are different events; neither proves a change has taken effect in Discord.
- `issue_link_code` starts account linking and `redeem_link` checks and consumes the code. `linked_member` and `still_linked_owner` recheck the current link and session. `request_approval` and `confirm_approval` handle the separately confirmed Media owner actions.
- The moderation dashboard can search case reasons without putting the search in the URL. `request_unban` requires explicit confirmation. `enqueue_unban` accepts only the eligible case, and the bot still checks the current Discord ban before applying a reversal. `claim_unban` leases a job, `ack_unban` records its outcome, and `expire_claims` marks old claims for manual verification rather than replaying them.
- Appeals use Discord sign-in to identify the applicant. `start` and `callback` tie the sign-in to the browser session. `record_review` records the decision; only final approval can queue the matching unban. The bot notifies the owner without including the private statement in the message. The appeal inbox stays behind its own access checks.

## Blog and release checks

- `BlogHostMiddleware` separates public Blog routes from the private editor. `published_posts` filters out drafts and future posts. `edit` saves, publishes, or unpublishes a post; it queues or cancels the Discord announcement in the same transaction. `available_slug` gives colliding titles distinct URLs without going past the 160-character URL cap.
- The files in `edge/` are a local proxy fixture, not a copy of the VPS configuration. I test the build, the behavior, and the rollback before production. A GitHub push on its own does not deploy anything.
- See the [function index](functions/README.md) for the exact definitions and [the changelog](../CHANGELOG.md) for the release history.
