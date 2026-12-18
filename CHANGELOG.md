# Evanescent changelog

Dates group verified work from previews, archives and release notes. They do not represent backdated Git commits. Earlier prototypes are included to show why later choices were made.

## December 18, 2026 · RC3 live · Homepage

- Restored the original looping GIF. The still portrait is used for devices that request reduced motion.
- Restored electric-blue waves that follow measured bass on all four hosted tracks, including mobile devices that play without Web Audio. Motion follows playback position and stops when paused or muted. No page-level toggle.
- Published two new fingerprinted assets and atomically switched the homepage HTML. Kept RC2 assets and HTML for rollback. Media and Blog remained on RC2.
- Verified 23 automated homepage tests and desktop Chromium, touch Chromium and mobile WebKit emulation. Public smoke checks confirmed the new build, GIF, audio ranges, report-only CSP and existing www redirect.

## December 18, 2026 · RC1 staging, then RC2 live · All sites

- Added a short electric-blue opening, removed the on-site motion toggle, kept device reduced motion, and added six usable navigation links without JavaScript. The title animation runs once. RC2 had temporarily switched the portrait to a still after the opening and dropped background audio reactivity; RC3 reversed both.
- Fixed initial Medal-dialog keyboard focus by focusing Close instead of the iframe. Escape, click-away and Close restore focus and resume a track only if it was previously playing. Keyboard events inside the cross-origin player remain outside the parent page's control.
- Added report-only CSP, HSTS, frame and MIME protections, referrer policy, and version hiding on the updated web hosts. Media HTTP traffic redirects to HTTPS, while ACME, legacy links and upload limits remain intact.
- Added gzip and immutable caching for fingerprinted homepage assets. HTML still revalidates; audio retains byte range support and private/login responses remain uncached.
- Added homepage and Blog share images and canonical metadata. Blog search is hidden before the first post, and the sitemap excludes unpublished entries. Blog avatar switched to a smaller animated WebP, with GIF fallback and a still for reduced motion.
- RC1 stayed in staging after a keyboard issue. RC2 passed 41 tests and local Nginx and browser checks. The first live cutover rolled back on a wrong www smoke-test expectation; the corrected cutover preserved that redirect and passed. No DNS, database, credential or upload changes.
- Physical iPhone and Android testing and real Medal playback were not confirmed.

## December 16, 2026 · Blog launch and production safeguards

- Launched the public HTTPS Blog, styled to match the existing sites.
- Added a private editor using the existing Media owner account, session and MFA, without a separate password store or cross-domain cookie.
- Added drafts, publish/edit/unpublish, stable slugs, categories, search, pagination and reading time. Drafts and scheduled posts are excluded from public listings.
- Matched the Blog portrait size to the homepage. Added distinct Blog and Media links in the homepage header, including on mobile.
- Reviewed accessibility, owner-only actions, and host routing. Established the production process: stage, review, obtain explicit GO, back up, deploy and verify. Logged the homepage security-header findings before applying any fixes.

## December 10–15, 2026 · Framework rewrite, player stabilization and Media accounts

### Homepage
- Rebuilt the site in React/Vite with actual shadcn/ui New York Radix components, shared dark-blue tokens and clearer sections.
- Tried Vidstack, then switched to the current Audiocn floating player. Consolidated playback into one audio element and one controller to fix overlapping songs and music continuing after pause. Added autoplay retry where browsers allow it, shuffle, seeking, cross-tab handoff, and music pause/resume around clips.
- Expanded the audio meter on desktop and mobile. Repackaged fragmented mobile audio as non-fragmented AAC and used measured durations to fix incorrect mobile track lengths.
- Replaced selected Medal clips and fixed responsive thumbnails. Expanded the library to 32 and made six appear per visit, cycling through the pool before repeating. Added the direct Discord profile link and animated browser tab title. Kept the custom favicon.
- Removed redundant copy, heavy decorative effects, and inconsistent spacing. Retained the portrait, clips, radio, and blue waves.

### Media
- Added invite-only signup, member email and password, verified email, owner MFA and separate member and owner dashboards.
- Introduced revocable per-device ShareX upload keys, private-by-default uploads, personal galleries and explicitly shared or unshared links. Legacy public links remained readable; legacy upload keys were retired.
- Added storage displays, safe deletion, quota enforcement, up to 15 members with 1 GiB each, plus a separate 2 GiB owner allocation. Added audited owner actions for private media inspection and deletion.
- Added Argon2 password handling, email resets with a five-minute cooldown, and verified email changes that preserve files and keys.
- Added per-member title, site label, description, alt text and accent color controls for shared-image embeds. Actual image and link stay fixed.
- Used real shadcn registry components to generate server-rendered styles without client-side React in the dashboards. Removed the login infographic and kept native controls accessible.

## December 6, 2026 · Concept and first Namecheap launch

- Started with a Material 3-inspired, informal profile page: animated portrait, three Medal clips, and socials at the bottom.
- Explored a lofi.cafe-style soundtrack, then chose city pop. Tried Spotify embeds before switching to full-length tracks with hosting permission, shuffled playback, and a low-volume autoplay attempt with a Play fallback.
- Made the navy/blue gradient move faster, experimented with aurora-like shapes and audio responsiveness, and added the looping custom avatar and cat-in-a-box favicon.
- Changed the planned domain from evanescent.lol to evanescent.cool. Launched the site over HTTPS on a Namecheap VPS.
- Expanded the clip layout and tested mobile playback. Explored a recent Reddit feed but did not count it as shipped without release evidence.
- Added the first ShareX-oriented screenshot host, upload keys, an owner dashboard, storage reporting and safe deletion. Distinguished direct image URLs from branded preview URLs for Discord and fixed the uploader config download.
