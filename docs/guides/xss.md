# Guide: cross-site scripting / XSS (OWASP Juice Shop)

> Target is the local Juice Shop on `127.0.0.1:3000`, started by `pentest/run-juiceshop.sh`.
> Nothing here points anywhere else. Read [RULES.md](../RULES.md) first — it binds you.

XSS is SQL injection's cousin: instead of smuggling SQL into a database query, you smuggle
HTML/JavaScript into a page. The app takes your input and writes it into the page without
escaping it, so the browser runs your script as if the site wrote it. Same root cause as
everything in this dojo — **the app trusts input it shouldn't.**

Start the range and open the scoreboard:

```
bin/grouse range up
open http://127.0.0.1:3000/#/score-board
```

**How you verify here is different from SQLi.** XSS fires in a browser, so `bin/grouse score`
(pure HTTP) does not cover it on purpose — a headless request can't prove a script executed.
You confirm each one the honest way: the payload pops its `alert` in *your* browser, and the
in-app scoreboard flips the challenge to solved. Nothing is marked done on faith.

---

## Why `<script>` usually does nothing

Your first instinct is `<script>alert(1)</script>`. Paste it in the search box and… nothing.
That's not the site being safe — it's how browsers parse HTML. A `<script>` tag injected into
the DOM *after* the page has loaded is not executed by the HTML parser, and Angular (Juice
Shop's framework) strips it besides. So you reach for a tag that carries script in an
*attribute*, which the browser does run on insert:

```html
<iframe src="javascript:alert(`xss`)">
```

The backticks dodge quote-escaping. This one payload clears most of the challenges below.

---

## 1. DOM XSS — the search box

Type this into the search field at the top of the page and hit enter:

```html
<iframe src="javascript:alert(`xss`)">
```

Juice Shop echoes your search term straight into the results heading, in the browser, with no
sanitising. The iframe lands in the DOM, the browser runs its `javascript:` URL, and the alert
pops. **Verify:** scoreboard flips `DOM XSS`. This is *DOM-based* XSS — the injection never
touches the server; client-side JavaScript wrote your input into the page.

## 2. Reflected XSS — the order-tracking page

Reflected XSS bounces off the server: your input goes up in a request and comes straight back
down in the response, unescaped. In Juice Shop it's the order-tracking result, which reflects
the `id` parameter. In the browser address bar:

```
http://127.0.0.1:3000/#/track-result?id=<iframe src="javascript:alert(`xss`)">
```

The page prints the `id` you passed into the result, the iframe executes, alert pops.
**Verify:** `Reflected XSS`. **Reflected vs DOM:** reflected makes a server round-trip (think a
link you send someone); DOM-based stays entirely client-side.

## 3. Bonus payload — same bug, specific string

The `Bonus Payload` challenge is the identical search-box injection, but it only scores for one
exact payload (a particular embedded iframe). It teaches nothing new about XSS — it's a scavenger
hunt — so don't lose time on it; the official write-up has the string if you want the tick:
<https://pwning.owasp-juice.shop/>.

## Persisted XSS — stored, and why it's worse

The dangerous class is *stored* (persisted) XSS: the script is saved server-side and runs for
**every** visitor who loads that page, not just you. Juice Shop's persisted challenges make you
bypass a client-side filter by talking to the REST API directly (devtools Network tab, or
`curl` against `127.0.0.1:3000`), because the Angular UI sanitises the field but the API does
not revalidate. That gap — client checks, server trusts — is the whole lesson, and it's the same
one as [SQL injection](sql-injection.md): validation at the client is decoration an attacker
skips by calling the API. Full steps in the official write-up; keep every request on
`127.0.0.1`.

---

## The fix, in one line

Escape on output, everywhere user input hits a page. Treat it as text, never as markup:

```js
// Angular binds {{ value }} as text by default — the bug is bypassing that with
// innerHTML / [innerHTML] / bypassSecurityTrust*. Don't. Let the framework escape.
element.textContent = userInput          // safe: rendered as text
element.innerHTML   = userInput          // unsafe: rendered as HTML
```

Plus a Content-Security-Policy that blocks inline script, so even a missed injection can't run.
Escaping is the fix; CSP is the seatbelt.

---

## When you finish

```
bin/grouse range down               # stop the target
```

Confirm the three scoreboard ticks (`DOM XSS`, `Reflected XSS`, `Bonus Payload`) before you
move on. Next category: broken access control / IDOR *(coming next on the roadmap)*.
