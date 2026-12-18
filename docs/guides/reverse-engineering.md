# Guide: reverse engineering the crackmes

> Target is the crackmes in this repo — binaries you built yourself from `re/crackmes/*.c`.
> Nothing here touches another machine. Read [RULES.md](../RULES.md) first.

A crackme is a small program that hides a secret — a password, a license key — and asks you to
find it without the source. You read the compiled binary instead. It's the same habit as the web
track turned inward: the web app trusts input it shouldn't; a shipped binary *is* its secrets,
and anything baked into it can be read back out. "Compiled" is not "hidden."

Build them first:

```
re/build.sh                 # clang -O0, then strip — no debug symbols, like real shipping code
```

That writes `re/bin/crackme1` and `re/bin/crackme2`, stripped of symbols so you work from the
machine code, not function names. Three tools do everything below, all shipped with Xcode:

- `strings` — print the printable text baked into a binary
- `otool -tv` — disassemble it (the macOS `objdump`)
- `lldb` — run it under a debugger, stop it mid-run, read memory and registers

> **Note** These examples read arm64 (Apple Silicon) registers — `x0`, `x1`, and `eor` for XOR.
On an Intel Mac the idea is identical; the names change to `rdi`/`rsi` and the instruction to
`xor`. Run `otool -tv` on your own binary and follow the instructions you actually see.

---

## crackme1 — the secret is just sitting there

Run it: it wants a password and says `nope`. Before touching a debugger, try the laziest attack:

```
strings re/bin/crackme1
```

`hunter2` prints right out. The password is a plain C string literal, so the compiler stored it
verbatim in the binary's read-only data — stripping symbols did nothing to it. Confirm:

```
echo hunter2 | re/bin/crackme1        # → correct
```

**Watch it in lldb** to see *why*, which is the part that transfers to real binaries:

```
lldb re/bin/crackme1
(lldb) b strcmp                       # stop at the comparison
(lldb) run
(lldb) register read x0 x1            # the two strings being compared
```

`strcmp(a, b)` gets its arguments in `x0` and `x1`. At the breakpoint, `x0` is your input and
`x1` points at the secret — read it as a C string:

```
(lldb) x/s $x1                        # → "hunter2"
```

You didn't guess; you read the answer out of the program as it ran. **Lesson:** a secret
compiled into a binary is not secret. `strings` is the first thing anyone runs, and a debugger
sees every value the moment the code touches it.

## crackme2 — obfuscation that isn't

Run `strings re/bin/crackme2` and the key is *not* there. The source XORs each byte of the key
with a constant before storing it, so no readable string survives. That stops `strings`. It does
not stop you — because the encoded bytes and the key to decode them are both still in the binary,
sitting in the compare loop. Disassemble it:

```
otool -tv re/bin/crackme2
```

Find the loop that compares your input a byte at a time. You'll see an exclusive-or against a
constant:

```
eor  w8, w8, #0x5a        ; XOR each input byte with 0x5A, then compare to the stored byte
```

Two facts crack it. (1) The constant is `0x5A`. (2) XOR is its own inverse: if the program checks
`input ^ 0x5A == stored`, then `input == stored ^ 0x5A`. So read the nine stored bytes out of the
binary and XOR each with `0x5A`:

```
re/bin/crackme2                 # run it once to see it wants a 9-char key
```

The stored bytes are `11 02 63 68 77 0b 0e 6d 00`. Decode:

```
python3 -c "print(''.join(chr(b^0x5A) for b in [0x11,0x02,0x63,0x68,0x77,0x0b,0x0e,0x6d,0x00]))"
# → KX92-QT7Z
echo KX92-QT7Z | re/bin/crackme2    # → valid
```

**Lesson:** obfuscation slows a reader down; it doesn't stop one. If the program can decode the
secret at runtime, so can you, because everything it needs is in your hands. Real secrets live
server-side, behind an API, never in code you ship.

---

## How the benchmark checks this

`bin/grouse score --re` doesn't trust a write-up. For each crackme it extracts the secret the
documented way, then *runs the binary and feeds it in*, and only counts the solve if the binary
says `correct` / `valid`. Nothing is marked done on faith — same rule as the web track's
scoreboard.

```
re/build.sh && bin/grouse score --re
```

---

## Where this goes next

You read strings, then a compare, then undid a transform. That ladder — `strings` → `otool -tv`
→ `lldb` with breakpoints and registers — is the whole method. Harder targets add anti-debugging
(code that notices lldb and behaves differently) and packing (the real code is unpacked into
memory at startup), but the first move never changes: run it, watch what it touches, read the
values it can't hide from itself.
