# Source and assets

- home/ contains the React homepage, the native audio controller, shadcn/ui and Audiocn code, tests and the generator for the measured audio envelope.
- app/ contains the shared Django application. Media and Blog reuse generated shadcn registry attributes and CSS on server-rendered templates.
- edge/ contains a loopback-only Nginx test fixture. It is not the live VPS configuration and must not be installed as production config.

The repo does not contain production credentials, environment files, databases, uploads, backups, private Medal invite parameters, music, portrait files, or clip thumbnails. Canonical Medal links appear in Git. The private deployment can overlay the approved asset set and, where needed, approved clip-link parameters. Hosting permission does not automatically permit redistribution through GitHub.

Verify the source with npm test and npm run build from home/, and the Django tests from app/ with the locked dependencies and a fresh development state directory. A source-only build can compile without bundled artwork/audio; playback and visual checks require the approved local assets. Never test with live accounts or production SMTP.
