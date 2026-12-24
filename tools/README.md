# tools/ — optional non‑interactive service‑mode helpers

**You do not need these for the mod.** The normal route is ma1co's Sony‑PMCA‑RE
`./pmca-console.py serviceshell` → `shell` (see [../docs/tutorial.md](../docs/tutorial.md)).

These two scripts exist for the **scriptable / AI‑agent route**, where a persistent service
session must be driven from many separate command invocations (the session can't live inside a
single interactive TTY). They were used to perform and verify this mod non‑interactively.

They import Sony‑PMCA‑RE, so you pass the path to a checkout of it.

## `senser_daemon.py`

Switches the camera from mass‑storage into service (senser) mode, authenticates, and holds the
session open behind a Unix socket. Exposes read‑only memory/HASP ops plus a camera **terminal**
(root shell): `termon`, `cmd` (run a shell line, capture output), `termoff`, `quit`.

```bash
# arg1 = path to a Sony-PMCA-RE checkout, arg2 = socket path
python3 senser_daemon.py /path/to/Sony-PMCA-RE /tmp/h3.sock
```

Run it detached (nohup/setsid) so it survives between client calls. The camera must be in
mass‑storage mode when it starts; it performs the switch itself.

## `senser_client.py`

Sends one JSON request to the daemon's socket and prints the JSON reply.

```bash
python3 senser_client.py /tmp/h3.sock '{"op":"termon"}'
python3 senser_client.py /tmp/h3.sock '{"op":"cmd","line":"uname -a","quiet":2}'
python3 senser_client.py /tmp/h3.sock '{"op":"cmd","line":"busybox md5sum /usr/dsc/app/systemData/SystemInfo.xml"}'
python3 senser_client.py /tmp/h3.sock '{"op":"quit"}'
```

Notes / gotchas (learned the hard way):
- A senser **memory‑dump read of an unmapped address wedges the USB pipe**; recovery is a
  battery‑pull cold start. The flash backup/edit flow uses the camera terminal + `dd`, which is
  not affected — stick to that.
- File‑control and backup‑preset senser commands are **not supported** on the DSC‑H3
  (they error); use the terminal shell.
- Requires libusb access (udev rule or sudo) and `pip install pyusb pycryptodomex`.
