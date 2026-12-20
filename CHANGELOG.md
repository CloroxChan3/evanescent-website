# Changelog

Evanescent started as a page for my clips and socials. It now includes a city-pop player, a screenshot host, and a blog. Entries from before Git come from previews, archives, and release notes.

## December 20, 2026: Interaction polish candidate

- Kept the homepage's Lightning background and gave the clip thumbnail a quick shimmer on hover or Tab. The effect stays inside the rounded image, and the card doesn't shift.
- Added short sign-in messages when Media takes time to respond. Native sign-in still works with the script blocked. Gallery and admin controls get clear focus and press feedback.
- The Discord dashboard now distinguishes a saved configuration from a request by the bot. Moderation confirmations and owner MFA are unchanged.
- Kept Blog slugs within 160 characters when titles collide. Added a function index and updated the repository guide.
- This is a local candidate, not a new production deployment.

## December 18, 2026: Discord moderation candidate

- Added a private case list and appeal inbox. Final approval queues an unban for the matching case only. Sent moderation alerts are opt-in and never ban someone in another server.

## December 18, 2026: Bot dashboard

- Fixed the dashboard so its form fills the screen on mobile. Module switches have room to wrap and are easier to tap. No settings or permissions changed.

## December 18, 2026: RC3 (homepage)

- Brought back the looping profile GIF and electric-blue waves. The waves follow the bass on all four tracks, including on mobile, and settle when the music is paused or muted. The site follows the device’s reduced-motion setting without a separate toggle.
- Passed 23 homepage tests and browser checks in Chromium and WebKit emulation. Verified the GIF, audio seeking support, and the existing `www` redirect on the live site.
- Kept RC2 ready for rollback. Media and Blog stayed on RC2.

## December 18, 2026: RC2 (homepage, Media, and Blog)

- Added the blue opening animation and navigation that works without JavaScript. Fixed keyboard focus when opening and closing Medal clips. Closing a clip resumes music only if it was playing before.
- Added report-only Content Security Policy (CSP) and additional security headers. Redirected Media to HTTPS without breaking existing links, upload limits, or certificate renewal.
- Compressed and cached versioned homepage files without caching private pages. Added share images, made the Blog avatar smaller, and kept unpublished posts out of the sitemap.
- RC1 stayed in staging after a keyboard issue. RC2 passed 41 tests and local nginx and browser checks. The first rollout was rolled back after a check expected the wrong `www` response; the retry verified the existing redirect. Physical phone testing and real Medal playback weren’t confirmed.

## December 16, 2026: Blog launch

- Launched the Blog with the same look as the homepage and Media. Added separate Blog and Media links to the homepage header, including on mobile.
- Added a private editor behind the existing Media owner login and MFA. Posts can be drafted, published, edited, or unpublished. The public site shows only published posts and supports categories, search, and pagination.
- Set up a release process: test in staging, review, get approval, then back up, deploy, and verify.

## December 10–15, 2026: Homepage rebuild and Media accounts

### Homepage

- Rebuilt the site with React, Vite, and shadcn/ui. Cut back the decoration and kept the blue waves, animated portrait, and clips.
- Switched from Vidstack to the floating Audiocn player. Using one player fixed overlapping songs and playback continuing after pause. Added shuffle, seeking, cross-tab handoff, and pause/resume around clips.
- Repackaged the tracks to fix incorrect durations on mobile. Autoplay starts at low volume where the browser allows it.
- Fixed Medal thumbnails and expanded the rotation to 32 clips, with six shown per visit. Added the direct Discord profile link and animated tab title.

### Media

- Added invite-only accounts, verified email, owner MFA, and separate member and admin dashboards. Passwords use Argon2; reset emails have a five-minute cooldown. Verified email changes preserve uploads and device keys.
- Made new uploads private until shared. Added revocable ShareX device keys, personal galleries, and safe deletion. Existing public links kept working; old upload keys were retired.
- Added storage tracking and limits: up to 15 members at 1 GB each, plus a separate 2 GB for the owner. Owner inspections and deletions are logged.
- Let members customize their Discord previews, including the title, description, and accent color. Kept the image and URL fixed. Used shadcn/ui styles on the server-rendered pages and removed the login infographic.

## December 6, 2026: First launch

- Started with a Material 3-inspired profile, three Medal clips, and social links. Launched `evanescent.cool` over HTTPS on a Namecheap VPS instead of using `evanescent.lol`.
- Tried lo-fi and Spotify before settling on shuffled, full-length city-pop tracks cleared for hosting. Added the animated blue background, looping avatar, and cat-in-a-box favicon.
- Built the first ShareX screenshot host with upload keys, storage tracking, and safe deletion. Added separate direct-image and branded Discord preview links and fixed the uploader config download.
- Explored a Reddit feed, but it isn’t listed as shipped.
