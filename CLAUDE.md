# grouse

A pentesting dojo that runs entirely on this Mac. No VM, no Docker. Public, live at grouse.jaybulb.com.

## Layout
- `pentest/` — OWASP Juice Shop on 127.0.0.1 (`run-juiceshop.sh`)
- `re/` — C crackmes (`build.sh`)
- `leetcode/` — algorithm problems with a self-test
- `bench/` — the benchmark: real solves scored against Juice Shop's own scoreboard
- `web/` — the landing; `web/book/` is the Handbook, generated from `docs/guides/*.md` by `tools/gen-book.py` (edit the guides, run the tool, never hand-edit `web/book/index.html`)
- `brand/` — the kit, `docs/` — guides, walkthrough, whitepaper, security, contributing

## Rules for any agent here
- `docs/RULES.md` is binding. Target is `127.0.0.1` or a listed training platform, nothing else.
- Never remove the loopback pin in `run-juiceshop.sh`. Juice Shop is broken on purpose.
- Keep docs current: a solve updates `*/progress.md` and `docs/WALKTHROUGH.md`, and new terminal
  output on the landing is recaptured, never mocked.
- Benchmark solvers stay off the reviews/marsdb endpoints, which crash the target on bad input.

## Deploy
`env -u CLOUDFLARE_API_TOKEN npx wrangler pages deploy web --project-name hackrange`. A push deploys nothing. The Pages project is still named `hackrange` on purpose; the site is grouse.jaybulb.com; f4lc0n.jaybulb.com and hackrange.jaybulb.com keep serving.

## The loop

The loop handoff is in `docs/LOOP-HANDOFF.md`: what the loop does, where things stand, what is next, and the restart prompt. Read it before restarting the loop.
