# Sony Cyber‑shot DSC‑H3 — optical zoom during movie recording

The DSC‑H3 (2007) blocks the **optical** zoom while you are recording a movie — you only get
digital zoom once recording starts. This repo documents how that lock was found through
reverse engineering and shows that it is a **single software config flag**, not a hardware
limit. Flipping it re‑enables optical zoom during video.

> ✅ **Confirmed working** on a real DSC‑H3: after the change, the lens zooms optically while a
> movie is recording.

- **The whole fix:** one value in a config file on the camera's internal flash
  (`movieZoom` in `SystemInfo.xml`): `false` → `true`.
- **No firmware flashing.** It's a plain text edit on a FAT filesystem, reachable through the
  camera's factory *service mode* — far lower risk than rewriting raw firmware.
- **Fully reversible.** Keep a backup of the one file (or the whole flash) and you can undo it.

## ⚠️ Read this first

- This is unofficial reverse engineering. **You do it at your own risk.** A camera can be
  bricked by careless writes to its flash. Nobody here takes responsibility.
- **Make a full firmware backup before touching anything** (see the tutorial). The per‑unit
  calibration/adjustment data in the camera's flash is unique to your camera and cannot be
  regenerated without Sony's service software — your backup is the only safety net.
- This repo ships **no Sony firmware or binaries.** You make your own backup from your own
  camera. Do not ask for, or redistribute, Sony's firmware images.
- Possible side effects while recording with optical zoom: the zoom motor can be audible on
  the (mono) soundtrack, and exposure/focus may visibly re‑adjust. See
  [docs/findings.md](docs/findings.md) for the `movieRecZoomSlow` companion flag.

## The change in one line

Inside `/usr/dsc/app/systemData/SystemInfo.xml` on the camera, in the `<cameraUniqueData>`
block:

```diff
- <xs0:movieZoom>false</xs0:movieZoom>
+ <xs0:movieZoom>true</xs0:movieZoom>
```

That file lives on the `/usr` partition of the camera's internal NAND, which is mounted
read‑write in service mode. You reach it with [ma1co's **Sony‑PMCA‑RE**](https://github.com/ma1co/Sony-PMCA-RE)
`serviceshell` (a root shell on the camera over USB).

## How to do it

- **Step‑by‑step for a human:** [docs/tutorial.md](docs/tutorial.md)
- **Prefer to be walked through it by an AI agent?** Paste the prompt in
  [docs/llm-agent-prompt.md](docs/llm-agent-prompt.md) into an LLM that can run a shell. It
  guides the whole thing: backup first, then the mod, with recovery steps.
- **The technical story (how the lock was found):** [docs/findings.md](docs/findings.md)
- **Optional automation helpers:** [tools/](tools/) (non‑interactive service‑mode scripts).

## Compatibility

Found and confirmed on the **DSC‑H3**. The camera platform (CXD4108 "Prius", Kinoma FSK app)
is shared by sibling 2007 Cyber‑shots (e.g. DSC‑H7/H9, T100, W90…), and several expose the
same `movieZoom` / `movieRecZoomSlow` flags in `SystemInfo.xml`. **Untested on other models** —
if you try one, make a backup first and please report back via an issue.

## Credits

- [ma1co/Sony‑PMCA‑RE](https://github.com/ma1co/Sony-PMCA-RE) — the service/senser‑mode USB tooling this relies on.
- [ma1co/fwtool.py](https://github.com/ma1co/fwtool.py) and the [nex‑hack](http://www.personal-view.com/faqs/sony-hack/hack-development) project — Sony camera firmware reverse engineering groundwork.

## License

Documentation and the scripts in this repo: [MIT](LICENSE). This project is not affiliated
with or endorsed by Sony.
