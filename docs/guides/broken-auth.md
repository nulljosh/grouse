# Guide: broken authentication (OWASP Juice Shop)

> Target is the local Juice Shop on `127.0.0.1:3000`, started by `pentest/run-juiceshop.sh`.
> Nothing here points anywhere else. Read [RULES.md](../RULES.md) first — it binds you.

[Access control](access-control.md) was the app forgetting to check *whether you're allowed a
thing*. Broken authentication is a step earlier: the app failing to establish *who you are* in
the first place — weak passwords, guessable recovery, password changes that skip the old one.
None of it needs an exploit payload. You log in as someone else because the login was never
hard to pass.

Start the range:

```
bin/grouse range up
open http://127.0.0.1:3000/#/score-board
```

One of these is HTTP and bench-scored; the rest you drive in the browser and confirm on the
in-app scoreboard. Use fake details throughout — no real passwords, ever.

---

## 1. Weak / default password

The admin account ships with `admin123`. No injection, just a guess:

```
email: admin@juice-sh.op      password: admin123
```

**Verify:** scoreboard flips `Password Strength`; this is the one the benchmark covers
(`bin/grouse score --pentest`, key `weakPasswordChallenge`). **Lesson:** weak and default
credentials fall to a wordlist in seconds, and they still start a huge share of real breaches.
The defence is a length-first password policy, a breached-password check, and rate-limiting so a
guess costs the attacker time.

## 2. Reset a password via its "security question"

Password *recovery* is a second front door, and it's usually weaker than the first. Juice Shop
resets a password if you answer the account's security question — "name of your eldest sibling",
"your favourite pet", and so on.

The problem: those answers aren't secrets. They're trivia you find in someone's public profile,
their photo captions, the `/about` page, or a quick search. Open the forgot-password flow, pick
a target user, and the answer is reconnaissance, not guessing. (The exact strings for Juice
Shop's named accounts are in the official write-up — <https://pwning.owasp-juice.shop/> — so you
practise the *method*, not memorise answers.) **Verify:** the matching `Reset … Password`
challenge.

**Lesson:** knowledge-based "security questions" are low-entropy public facts. They're not a
second factor — they're a second password everyone already knows. Kill them; use a real reset
token sent out of band, and offer MFA.

## 3. Change a password without the current one

Open devtools and watch the change-password request. In Juice Shop it's a **GET**:

```
GET /rest/user/change-password?new=<x>&repeat=<x>
```

Notice what's missing: `current`. The endpoint never asks for the password you're replacing, so
anyone who can make the request in your session can set a new one — and because it's a GET, it
rides along on any link or image the victim loads (classic CSRF). **Verify:** the
`Change … Password` challenge.

**Lesson:** two bugs stacked. (a) A sensitive change must require re-authentication — prove you
know the current password. (b) State-changing actions belong on POST with an anti-CSRF token,
never on a GET that a page can fire for you.

---

## The fix

Authentication is a chain; it's only as strong as its weakest link, and recovery is usually it.

- **Passwords:** bcrypt/argon2 at rest, length over complexity rules, screen against known
  breaches, rate-limit and lock-out on failed attempts.
- **Recovery:** out-of-band, single-use, expiring tokens. No knowledge-based questions.
- **Sensitive changes** (password, email, MFA): require the current password or a fresh re-auth,
  over POST, with CSRF protection.
- **Offer MFA**, so one leaked password isn't game over.

---

## When you finish

```
bin/grouse score --pentest          # confirms the weak-password tick
bin/grouse range down               # stop the target
```

That closes the headline categories: [SQLi](sql-injection.md), [XSS](xss.md),
[access control / IDOR](access-control.md), and broken auth. Everything else in Juice Shop is a
variation on these five ideas — find the form, read the request, try breaking the same category.
