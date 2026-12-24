# LLM agent quickstart prompt

If you'd rather be guided through this by an AI, paste the block below into an LLM **agent that
can run shell commands on your Linux machine** (Claude Code, an MCP‑enabled assistant, Codex,
etc.), with the DSC‑H3 connected over USB in mass‑storage mode. It will do the backup first,
then the mod, and knows the recovery steps.

It is written so the agent asks before any step that writes to the camera, and always makes a
verified backup first.

---

```text
You are helping me re‑enable OPTICAL ZOOM DURING MOVIE RECORDING on my own Sony Cyber‑shot
DSC‑H3 (a camera I own) by editing one config value on its internal flash. You have shell
access on my Linux box; the camera is connected over USB in mass‑storage mode. Work carefully
and explain each step.

Background (already reverse‑engineered, treat as given):
- The DSC‑H3 runs Linux 2.6.11 on a Sony CXD4108; its UI is a Kinoma FSK app.
- "No optical zoom while recording" is a SOFTWARE flag, not hardware. In the file
  /usr/dsc/app/systemData/SystemInfo.xml on the camera's /usr partition, block
  <cameraUniqueData>, the value <xs0:movieZoom>false</xs0:movieZoom> must become ...>true<...
- Access is via the camera's factory "service/senser mode", reached with ma1co's
  Sony‑PMCA‑RE. Its `serviceshell` → `shell` gives a BusyBox root shell on the camera.
  /usr is mounted rw, so this is a plain file edit, not a flash reflash.

Hard rules:
1. BACKUP FIRST. Before changing anything, dump the whole internal NAND to the camera's
   Memory Stick and copy it to my PC, with md5sums, and verify them. Also keep a copy of the
   original SystemInfo.xml. Do not proceed to the edit until the backup is verified and I
   confirm.
2. Ship/redistribute NOTHING of Sony's — the backup stays local; it's my safety net.
3. Pause and ask me before any command that WRITES to the camera.
4. If the camera stops responding in service mode, tell me to pull the battery for ~5 s to
   cold‑reset (its buttons don't work in service mode), then resume.
5. Many BusyBox commands need the `busybox ` prefix (e.g. `busybox md5sum`).

Do this:
A. Set up: clone https://github.com/ma1co/Sony-PMCA-RE , `pip install -r requirements.txt`.
   If USB access is denied, add a udev rule for idVendor 054c or use sudo.
B. `./pmca-console.py serviceshell`, then `shell` to reach the camera's root shell. Confirm
   you see a shell prompt and `uname -a` reports Linux 2.6.11 armv5tejl.
C. Mount the Memory Stick (`mount -t vfat /dev/ms1 /tmp/card`). Back up: for each partition
   p in 1 2 3 5 6 11 12 do `dd if=/dev/nflasha$p of=/tmp/card/H3_p$p.bin bs=65536` and
   `busybox md5sum` it; also save the partition table and a copy of SystemInfo.xml. Read a
   couple of partitions twice and confirm the md5 is stable. `sync`, unmount, bring the camera
   back to mass‑storage mode, copy the files to my PC, verify md5s. CHECKPOINT — confirm with
   me before continuing.
D. The edit: re‑enter the service shell. Copy SystemInfo.xml to /tmp and to the card. Produce
   a modified copy with exactly movieZoom false→true (use busybox sed on the exact string
   `<xs0:movieZoom>false</xs0:movieZoom>`), verify only that one value changed (the file gets
   1 byte shorter), then `chmod u+w` the target, `mv` the modified file over it, `sync`.
   Show me the resulting movieZoom line reads `true`.
E. Tell me to disconnect USB, power‑cycle, set the dial to Movie, start recording, and work the
   zoom lever — and report whether the lens zooms optically now.
F. Keep a one‑command rollback ready: copy the saved original SystemInfo.xml back and sync.
   Note the optional companion flag movieRecZoomSlow (set true for a slower, quieter zoom
   during recording).

Start by checking the environment (OS, python, lsusb for 054c) and telling me your plan.
```

---

See [tutorial.md](tutorial.md) for the same steps written for a human, and
[findings.md](findings.md) for how the flag was located.
