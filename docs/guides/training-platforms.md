# Guide: where to go next — the training platforms

> These are the only targets outside this repo that [RULES.md](../RULES.md) allows, and only
> inside the targets each one hands you, under its own terms. grouse's loopback guard can't reach
> here — your discipline is the guard now. Attack what the platform gives you, nothing past it.

Juice Shop and the crackmes teach the ideas on rails. These five platforms are where you use them
on targets you've never seen — all of them legal, sanctioned, and built to be attacked. Every
technique in Parts I and II still applies; what changes is that nobody tells you which bug is
where. Start at the top of this list and work down: it runs easy to hard.

The one rule that travels everywhere: **the scope is whatever the platform authorizes, and not
one host further.** Their VPN, their assigned box, their terms of service — that is your rules of
engagement. Pivoting off their target to the wider internet is the same crime [RULES.md](../RULES.md)
warns about, dressed up as practice.

---

## 1. PortSwigger Web Security Academy — start here

Free, runs entirely in the browser, no VPN, no setup. Written by the people who make Burp Suite,
and it's the natural next step straight out of [Part I](sql-injection.md): a structured lab per
vulnerability class, each mapping to a chapter you've already read — SQL injection, XSS, access
control, authentication, and well past them.

- **Who it's for:** anyone who liked the web track and wants depth.
- **Start:** make a free account at portswigger.net/web-security, pick the "SQL injection" or
  "Cross-site scripting" learning path, and solve the labs in order.
- **Scope:** the lab instances it spins up for you. Each has its own URL; stay on it.

## 2. OverTheWire — the command line, as a game

Free SSH "wargames." **Bandit** is the one to begin with: ~30 levels, each a small puzzle that
teaches a Unix skill — pipes, permissions, finding files, reading odd formats — and hands you the
password to the next. It builds the shell fluency the [reverse-engineering](reverse-engineering.md)
track leans on.

- **Start:** `ssh bandit0@bandit.labs.overthewire.org -p 2220` (password `bandit0`), then follow
  the level notes on overthewire.org/wargames/bandit.
- **Scope:** the OverTheWire servers, over SSH, as the game intends. Nothing else on their network.

## 3. picoCTF — capture-the-flag, beginner-first

Free, from Carnegie Mellon, aimed at students. CTF style: find a hidden "flag" string in a
challenge spanning web, reverse engineering, crypto and forensics. The **picoGym** is the
always-open practice set.

- **Start:** account at picoctf.org, open picoGym, filter by "Beginner."
- **Scope:** the challenge files and instances it gives you.

## 4. TryHackMe — guided rooms

Guided "rooms" that walk you from zero, in the browser or over a VPN. A free tier covers a lot; a
cheap subscription unlocks more. Best when you want a hand held a little.

- **Start:** the "Complete Beginner" or "Web Fundamentals" path at tryhackme.com.
- **Scope:** the room's target machine, reachable only while your room is running and you're on
  their VPN.

## 5. Hack The Box — machines, no hand-holding

Vulnerable "boxes" you enumerate and exploit end to end over an OpenVPN connection. Harder, and
deliberately less guided. Use **HTB Academy** (guided modules) and the free **Starting Point**
machines first; the main labs assume you can find your own way in.

- **Start:** account at hackthebox.com, do Starting Point, download your `.ovpn` and connect
  before you touch a box.
- **Scope:** *only* the machine assigned to your session. HTB is strict about this, and so should
  you be — other players' boxes and HTB's own infrastructure are out of bounds.

---

## Carrying grouse with you

None of these needs grouse installed — but the habit does. Before you point a tool anywhere, ask
the two questions from [RULES.md](../RULES.md): do I own this or hold permission, and is it in
scope? On a platform the answer is yes *for the target they gave you* and no for everything else.
Write the target out in full, the way `bin/grouse` forces you to on localhost, and you'll never
drift off it by accident.
