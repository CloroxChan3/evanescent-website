---
name: token-efficiency
description: Keep context small while working in this repository. Use when a task needs code exploration, long command output or many file reads, or when asked to save tokens.
---

# Token efficiency

Most tokens go on files and command output, which are sent again on every later turn. Read less, and keep it short.

## Find code

1. Use `docs/repository-layout.md` to pick the folder.
2. Search the function index instead of opening it. The three files total about 150 KB:
   `grep -n "function_name" docs/functions/*.md`
3. Each entry gives a file and line. Read that range, not the whole file.
4. Skip `package-lock.json`, `requirements.lock`, built CSS and vendored code unless the task is about them.

## Run commands

- Run the narrowest check first, and the full suite once at the end:
  - From `app/`: `python manage.py test host.test_blog`, then `python manage.py test`
  - From `home/`: `node --test tests/<file>`, then `npm test`
- Cut long output to the part you need with `| tail -40` or `grep -n`. If a check fails, read the first failure in full.
- Start with `git diff --stat`, then diff the files that matter.
- Do not read a file again if it has not changed.

## Use skills

- Load a skill only when the task needs it. Usually one is enough.
- Open a skill's reference files only when its main file sends you there.

## Reply

- Lead with the result. Do not paste whole files or repeat a diff.

Never save tokens by skipping a security check, a needed test, or an error message.
