# Guide: SQL injection (OWASP Juice Shop)

> Target is the local Juice Shop on `127.0.0.1:3000`, started by `pentest/run-juiceshop.sh`.
> Nothing here points anywhere else. Read [RULES.md](../RULES.md) first — it binds you.

SQL injection is one bug wearing three hats. The app glues your input straight into a SQL
string, so if you send SQL instead of a value, the database runs it. Everything below is that
sentence. Do each challenge yourself in the browser first, then read why it worked.

Start the range and the scoreboard:

```
bin/grouse range up                 # Juice Shop on 127.0.0.1:3000
open http://127.0.0.1:3000/#/score-board
```

The scoreboard is the honest judge: a payload that returns `200` but doesn't exploit anything
never flips a challenge to solved. `bin/grouse score --pentest` fires these same solves and
checks each one against `/api/Challenges`.

---

## Find the injection point

Before a payload, prove the bug exists. Put a single quote in a field that looks like it hits
the database and watch for a 500 or a SQL error:

```
email = '
```

The login form answers with a SQLite syntax error. That error *is* the vulnerability: your
quote reached the query and broke it, which means your SQL would have run too. Real apps should
never show this; in Juice Shop it's the green light.

---

## 1. Login Admin — the classic bypass

The login builds roughly:

```sql
SELECT * FROM Users WHERE email = '<you>' AND password = '<hash>'
```

Send this as the **email**, any password:

```
' OR 1=1--
```

- `'` closes the email string early.
- `OR 1=1` makes the `WHERE` always true.
- `--` comments out the rest, including the password check.

You log in as the first row in the table — the administrator. **Verify:** the scoreboard flips
`Login Admin`. (`bin/grouse score` key: `loginAdminChallenge`.)

## 2. Login Bender / Login Jim — aim it

Same bug, pointed at one account instead of the first row. Email, any password:

```
bender@juice-sh.op'--
jim@juice-sh.op'--
```

The quote closes the string right after a real address and `--` drops the password check, so
you land in that specific account. **Verify:** `Login Bender` / `Login Jim`.

**Lesson for 1 and 2:** never build SQL by concatenating strings. Use parameterised queries —
the database then treats your input as a value, never as code, and the quote is just a quote.

## 3. Database schema — UNION dump

The product search is injectable too, and a search returns rows, so you can bolt a second query
onto the first with `UNION`. `UNION` needs the same number of columns as the original query —
nine here — and `sqlite_master.sql` holds every table's `CREATE TABLE` statement.

Search for:

```
qwert')) UNION SELECT sql,'2','3','4','5','6','7','8','9' FROM sqlite_master--
```

- `qwert'))` closes the original `WHERE (( ... ))` grouping Juice Shop uses.
- `UNION SELECT sql,'2',…,'9'` returns nine columns; the first is each table's definition.
- `FROM sqlite_master` is SQLite's catalogue of every table.

The search results now list the whole schema — the map for everything you attack next.
**Verify:** `Database Schema` (`dbSchemaChallenge`).

**Lesson:** one injection point leaks the shape of the entire database. Finding the column
count (try `','2',… ` with more/fewer values until the error clears) is the only real work.

---

## The fix, in one line

Parameterise. Every language has it:

```js
db.get('SELECT * FROM Users WHERE email = ? AND password = ?', [email, hash])
```

The `?` placeholders are sent to the driver separately from the data, so `' OR 1=1--` arrives
as a literal email that matches no one. No concatenation, no injection. An ORM does this for you
until you hand-write a query and glue a string in — which is exactly where real SQLi still lives.

---

## When you finish

```
bin/grouse score --pentest          # confirm the three above are scored
bin/grouse range down               # stop the target
```

Next category: [cross-site scripting](xss.md) *(coming next on the roadmap)*.
