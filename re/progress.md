# Crackme progress

- [x] crackme1 — find the password with `strings` first, then confirm with lldb
- [x] crackme2 — `strings` won't show it plainly; use `otool -tv` to read the compare loop
- [x] crackme3 — anti-debug: lldb gets `debugger detected`, so read the XOR loop statically
- [x] crackme4 — toy packer: the key only exists at runtime; `b strcmp` and read it from memory

Workflow for each: `otool -tv bin/crackmeN` to read the disassembly, or `lldb bin/crackmeN`
then `b main`, `run`, `disassemble`, step with `si`/`ni`, inspect registers with `register read`.
