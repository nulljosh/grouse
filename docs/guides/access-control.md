# Guide: broken access control / IDOR (OWASP Juice Shop)

> Target is the local Juice Shop on `127.0.0.1:3000`, started by `pentest/run-juiceshop.sh`.
> Nothing here points anywhere else. Read [RULES.md](../RULES.md) first — it binds you.

The last two guides smuggled *code* into a query ([SQLi](sql-injection.md)) or a page
([XSS](xss.md)). This one needs no payload at all. Broken access control is the app checking
*who you are* but never *whether you're allowed this specific thing*. You just ask for the thing.
It's the number-one risk on the OWASP Top 10 for a reason: there's no clever trick to defend
against, only a check the developer forgot to write.

Start the range:

```
bin/grouse range up
open http://127.0.0.1:3000/#/score-board
```

Two of the three below are browser/token work you verify on the in-app scoreboard by hand; the
confidential-document one is pure HTTP, so `bin/grouse score --pentest` already covers it.

---

## 1. IDOR — view another user's basket

IDOR (Insecure Direct Object Reference) is the pure form: the app hands you an object by its id
and trusts the id you send back. Your basket lives at `GET /rest/basket/<id>`, and the server
returns whatever id you ask for — without checking the basket is yours.

1. Register and log in (fake details — [RULES.md](../RULES.md)). Add an item so you have a basket.
2. Open devtools → Network, reload the basket. Find the call `GET /rest/basket/<n>` — `<n>` is
   *your* id.
3. Replay it with a different number (edit the URL, or right-click → replay in devtools):
   `GET /rest/basket/1`, `/rest/basket/2`, …

Each returns another user's basket contents as JSON. **Verify:** scoreboard flips `View Basket`.
Nothing was hacked — you asked for object #2 and the server handed it over.

## 2. Forced browsing — the admin section

Same bug at the page level: a privileged route with no guard on it. Point your browser straight at:

```
http://127.0.0.1:3000/#/administration
```

The admin panel loads. The link is hidden from normal users, but *hiding* a route is not
*protecting* it — the route answers anyone who types it. (Pair this with the SQLi login bypass
from guide 1 if you need an admin session first.) **Verify:** `Admin Section`.

## 3. Confidential document — a file left in the open

The bluntest version: a sensitive file dropped in a folder the web server lists and serves.

```
curl http://127.0.0.1:3000/ftp/acquisitions.md
```

No auth, no trick, just a URL nobody meant you to visit. "Nobody knows the link" is not access
control. **Verify:** `Confidential Document`. This one is HTTP-only, so it's scored by the
benchmark — run `bin/grouse score --pentest` and watch `directoryListingChallenge` pass.

> The same `/ftp` folder hides harder variants that filter by extension. You bypass the filter
> with a null-byte / double-encoding trick (`...md%2500.key`). That's path-traversal territory —
> the official write-up has it: <https://pwning.owasp-juice.shop/>. Keep every request on
> `127.0.0.1`.

---

## The fix

There's no input to escape here — the fix is a check, on the server, on every request:

```js
// Don't trust the id in the request. Scope the query to the authenticated user.
const basket = await Basket.findOne({ where: { id: req.params.id, UserId: req.user.id } })
if (!basket) return res.sendStatus(403)      // not yours → forbidden, not found
```

Three rules behind it:

- **Deny by default.** A route is closed until something explicitly opens it, not open until
  someone remembers to close it.
- **Check at the object, not the menu.** Hiding a button or a link is UI, not security. Enforce
  on the endpoint the button calls.
- **Never serve user data by a guessable id without an ownership check** — sequential ids
  (`1, 2, 3…`) make IDOR a counting exercise.

---

## When you finish

```
bin/grouse score --pentest          # confirms the confidential-document tick
bin/grouse range down               # stop the target
```

That's the three headline injection/access categories — [SQLi](sql-injection.md),
[XSS](xss.md), and broken access control. Broken authentication (weak passwords, password
reset) is its own guide, still on the roadmap.
