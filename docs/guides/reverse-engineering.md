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

## crackme3 — it knows you're watching

Try the crackme1 move: `lldb re/bin/crackme3`, `run`. It prints `debugger detected` and quits
before it ever asks for a key. That's **anti-debugging**: first thing, the program asks the kernel
whether it is being traced (a `sysctl` call that reads the `P_TRACED` flag on its own process),
and if lldb is attached it refuses to play.

You have two ways round it, and both are worth knowing:

1. **Patch the check.** In lldb, stop at the branch after the check and flip the result, or skip
   the call. Real anti-debug is often several checks deep, so this gets tedious fast.
2. **Don't run it at all. Read it.** A debugger check only fires when the code *runs*. Static
   analysis never runs it, so there's nothing to detect. This is the faster route here.

```
otool -tv re/bin/crackme3
```

The compare loop looks just like crackme2's, with a different constant. On Intel it's
`xorl $0xa7, %eax`. The key is nine bytes stored XORed with `0xA7`. Read those bytes, XOR each with
`0xA7`, and you have it. Feed it in without a debugger attached:

```
echo <your key> | re/bin/crackme3       # → valid
```

**Lesson:** anti-debugging fights *dynamic* analysis. It does nothing against someone who reads
the binary instead of running it. A protection that only works while you watch the program is a
speed bump.

## crackme4 — the key only exists at runtime

`strings re/bin/crackme4` prints a few junk-looking characters, and they aren't the key. Disassemble
it and look for a compare against a constant: there isn't one. This is a toy version of
**packing**. The key never exists in the file. At startup a decoder loop rebuilds it in memory from
scrambled bytes, and only *then* does the program compare it against your input with `strcmp`.

crackme3 locked out the debugger, so you went static. This one makes static reading slow, so go
dynamic. Let it unpack, then read the memory:

```
lldb re/bin/crackme4
(lldb) b strcmp
(lldb) run
(lldb) register read rsi            # Intel: strcmp's 2nd argument. Apple Silicon: x1
(lldb) x/s $rsi                     # the unpacked key, sitting in memory
```

By the time `strcmp` runs, the decoder has already done your work. Or replicate the decoder
statically: `otool -tv` shows `xorl $0x3c` then `subl $0x10` on each stored byte. Undo both and you
get the same answer.

**Lesson:** packing hides the secret *at rest*, in the file. It can't hide it *in use*: the program
has to unpack it to use it, and the moment it does, a debugger can read it. Pair this with crackme3
and you have the whole contest. Protections against reading lose to running, and protections
against running lose to reading.

---

## How the benchmark checks this

`bin/grouse score --re` doesn't trust a write-up, and no answer is written into it. For each
crackme it knows only what you would read off the disassembly: the transform's constants and the
key's length. It *searches* the binary for the secret. It decodes every stretch of bytes with that
transform, keeps the ones that come out key-shaped, and runs the binary on each. A solve counts only
when the binary itself prints `correct` or `valid`, matched as a whole word so `invalid` never
counts.

```
re/build.sh && bin/grouse score --re
```

---

## Where this goes next

You read strings, then a compare, undid a transform, read past an anti-debug check, and let a
packer unpack for you. That ladder is the whole method: `strings`, then `otool -tv`, then `lldb`
with breakpoints and registers. Real targets stack these defences and add more (real packers,
obfuscated control flow, checks hidden in odd places), but the first move never changes. Run it,
watch what it touches, and read the values it can't hide from itself.
