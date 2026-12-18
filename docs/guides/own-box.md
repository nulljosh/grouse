# Guide: your own targets — spin up a box and point grouse at it

> [RULES.md](../RULES.md) allows machines you own, on a network you own, when you set them up as
> a target. The safest way to stay inside that rule — and inside grouse's guard — is to keep the
> target on `127.0.0.1`. This guide shows how, and is honest about where the guard ends.

Juice Shop is broken on purpose and the crackmes hide known secrets. The next step in difficulty
is a target nobody pre-solved for you: a real app you run, your own project, or a deliberately
vulnerable box you stand up yourself. The trick is doing it without leaving the locked room.

## Keep it on loopback — that's the whole move

`bin/grouse` refuses any target that isn't `127.0.0.1`. That's not a limitation to work around;
it's the guarantee that you can never point a tool at the wrong thing by accident. So the goal is
simple: make *your* target reachable at localhost, and the guard keeps protecting you.

**A container, bound to loopback only:**

```
docker run -d -p 127.0.0.1:8080:80 vulnerables/web-dvwa
```

The `127.0.0.1:` prefix is doing the work — without it Docker publishes to every interface, the
way `run-juiceshop.sh` warns about. Now it answers only on your machine:

```
bin/grouse recon 127.0.0.1
gobuster dir -u http://127.0.0.1:8080 -w <wordlist>
```

**A VM you own:** run the vulnerable OS in VirtualBox/UTM and forward its port to the host's
loopback (guest `:80` → host `127.0.0.1:8080`). Same result: you attack `127.0.0.1`, the guard is
happy, and nothing is exposed to your network.

**Good self-hosted targets** (all deliberately vulnerable, all free, run them bound to localhost):

- **DVWA** — Damn Vulnerable Web Application, the classic
- **OWASP WebGoat** — lessons with a built-in guide
- **OWASP Mutillidae II** — broad, OWASP-Top-10 shaped

Use fake data inside them, the same as Juice Shop. Tear the container or VM down when you finish:

```
docker ps          # find it
docker rm -f <id>  # stop and remove
```

## Where the guard ends — read this before you step past it

[RULES.md](../RULES.md) also allows a *separate* machine on a network where **every** device is
yours. grouse will not help you there: the guard refuses anything but loopback on purpose, because
"I own this" is a claim it can't verify, and a typo pointed at a LAN address is how people hit a
neighbour's device by mistake. (That's also why the `grouse scope` allowlist on the roadmap is on
hold — it would trade a guarantee the code can prove for one it can only trust.)

If you genuinely own the whole network and choose to test a real box on it, you are stepping
outside grouse's guarantee and taking the responsibility yourself:

- Write the target out in full, every time. Never a hostname you didn't type on purpose.
- Never scan a range — no `/24`, no sweeping the LAN to "find" the box. You already know its address.
- One host, the one you set up. If you're unsure whether a device is yours, it isn't in scope.
- Re-read [RULES.md](../RULES.md) first. Unauthorized access is a crime even on a network you
  think is all yours.

The dojo's whole argument is that the safe default — loopback only — is also the one where you
learn the most, because you can break anything without a second thought. Keep your own targets
there and you never have to make the harder call.
