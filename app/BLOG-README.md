# Evanescent Blog

The blog runs in the same Django app as Media. The editor lives on the Media host so it can use the existing owner login and MFA. The public blog doesn’t get that session cookie.

- Public host: `blog.evanescent.cool` (only index and published article routes).
- Private editor: `https://img.evanescent.cool/admin/blog/`.
- New posts are drafts until Publish is selected. Published posts can be edited or unpublished; slugs remain stable through edits. Paragraph breaks are supported; body is escaped plain text, not executable HTML.
- Public listings include categories, search, pagination and reading time. Unpublished and scheduled-future content is excluded from public responses; no browser caching of article content.
- The existing shadcn server-rendered registry components and design tokens are reused. CSS is separated between public and private areas.

## Run and verify

Use the existing application's locked dependencies; no new runtime dependency. On a development database, apply migrations with `python manage.py migrate`, then run `python manage.py test host`. In production, make a consistent database backup, verify the existing code matches the baseline, stage the changed files, apply migration 0005, collect static files and restart the existing service. Configure the dedicated HTTPS blog hostname to proxy to the same application, with Host preserved and static resources served locally. Never share the Media session cookie across hosts. Test both domains before publishing.

No sample articles, production database, credentials or secrets are included.

The public Blog uses the existing Midone registry for buttons, search and categories. Cards remain shadcn. The Blog HTTPS server must explicitly serve `/static/midone.css` from the same public CSS file as Media; keep the blanket denial for other unapproved static routes.

Media's shared forms use the Midone 0.2.4 registry field, progress and checkbox geometry; storage progress and confirmations stay native for keyboard access, validation and CSP. Account color uses the native browser color picker. Cards are still shadcn.
