# Claude skills

Claude Code loads these when it works in this repository. Each session starts with only the names and descriptions. The full text loads when a skill is used.

Each copy is fixed at the linked version, so it changes only when someone updates it here. To turn a skill off, delete its folder.

| Skill | Source | License | Changes from the source |
| --- | --- | --- | --- |
| `frontend-design` | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/frontend-design) | Apache-2.0 | None. |
| `web-design-guidelines` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/web-design-guidelines) | MIT (stated in the source README) | None. |
| `shadcn` | [shadcn-ui/ui](https://github.com/shadcn-ui/ui/tree/b37b8de86abf8da35698ac8a0249118959330ed6/skills/shadcn) | MIT | Removed the line that ran `npx shadcn@latest` whenever the skill loaded, and the setting that let any `npx shadcn@latest` command run without asking. Pointed it at `home/`. Left out the upstream test file. |
| `accessibility` | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills/tree/afa8da942115f2961fdbfa80807ea0b232ff6c00/skills/accessibility) | MIT | Removed a link to a skill that is not included. |
| `core-web-vitals` | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills/tree/afa8da942115f2961fdbfa80807ea0b232ff6c00/skills/core-web-vitals) | MIT | None. |
| `performance` | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills/tree/afa8da942115f2961fdbfa80807ea0b232ff6c00/skills/performance) | MIT | None. |
| `seo` | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills/tree/afa8da942115f2961fdbfa80807ea0b232ff6c00/skills/seo) | MIT | Removed a link to a skill that is not included. |
| `animation-performance` | [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/animation-performance) | MIT | None. |
| `webapp-testing` | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/webapp-testing) | Apache-2.0 | Server output goes to a log file, and cleanup stops the whole server, not just its shell. |
| `django-access-review` | [getsentry/skills](https://github.com/getsentry/skills/tree/c6bfe453920f579a497019f3b03e8adbf182c32d/skills/django-access-review) | Apache-2.0 | Removed the setting that let it run any shell command without asking. |
| `django-perf-review` | [getsentry/skills](https://github.com/getsentry/skills/tree/c6bfe453920f579a497019f3b03e8adbf182c32d/skills/django-perf-review) | Apache-2.0 | Removed the setting that let it run any shell command without asking. |
| `find-bugs` | [getsentry/skills](https://github.com/getsentry/skills/tree/c6bfe453920f579a497019f3b03e8adbf182c32d/skills/find-bugs) | Apache-2.0 | Compares against `origin/main` with plain git. |
| `systematic-debugging` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/systematic-debugging) | MIT | Points to the skills in this folder, not a plugin. |
| `verification-before-completion` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/verification-before-completion) | MIT | None. |
| `token-efficiency` | Written for this repository | - | - |
