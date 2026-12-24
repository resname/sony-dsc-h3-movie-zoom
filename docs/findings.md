# Findings — where the movie‑zoom lock lives

Reverse engineering of a DSC‑H3's internal firmware, done entirely from a backup of the
camera's own flash. Summary: the "no optical zoom while recording" behaviour is an
**application‑level software policy** gated by a config flag, not a hardware limitation.

## Platform

- **SoC:** Sony CXD4108 ("Prius"), 2× ARM926EJ.
- **OS:** Linux 2.6.11 (build 2007‑09‑26), BusyBox 1.01, cramfs root, several vfat partitions
  on a ~63 MB internal NAND (`/dev/nflasha`).
- **Camera app:** a **Kinoma FSK** application — compiled XS bytecode (`/usr/dsc/fsk/dsc.xsb`)
  plus XML view scripts (`/usr/dsc/app/scripts/…`) and native `.so` modules
  (`dscUtil.so`, `BrewUnified*.so`, `libpro*.so`, `libSnr.so`).

## Flash layout (internal NAND, `/dev/nflasha`, 512‑byte sectors)

Partition table magic `8246` at sector 0. Partitions (from `/sys/block/nflash0/*`):

| Node | Start | Size | Mount / role |
|---|---|---|---|
| nflasha1 | 256 | 2 MB | vfat — bootloader files (`vmlinux`, `initrd.img`, `EXBL`) |
| nflasha2 | 4352 | 1.5 MB | `/boot` (vfat) — updater, factory, backup copies |
| nflasha3 | 7424 | 4 MB | `/usr2` (vfat) — boot/rootfs images |
| nflasha5 | 15616 | 3.5 MB | vfat — `sa.bin`, `av.bin` |
| nflasha6 | 22784 | 11 MB | **`/usr` (vfat) — camera app, libs, config** |
| nflasha11 | 45312 | 32 MB | raw — low‑level camera/ISP firmware blob |
| nflasha12 | 110848 | 6 MB | raw |

## How the lock was located

1. **Not a hidden UI.** In `viewStillControl.xml` the zoom bar (`idZoomBar`) is present and
   active in every movie view mode, including the recording mode `idMovieCapture`. So the UI
   isn't simply hiding zoom during recording — a code path decides.
2. **Soft policy flags in the app bytecode.** `dsc.xsb`'s symbol table contains explicit
   state names: `OpticalDisable`, `DigitalDisable`, `canZoom`, `checkZoomStop`,
   `ZoomCondition`, `cZoomInvalid`, alongside the lever handlers `doZoomTelePush` /
   `doZoomWidePush` / `…FastPush`. That's a disable‑flag policy, not a hardware wall.
3. **The config flag.** `/usr/dsc/app/systemData/SystemInfo.xml`, block `<cameraUniqueData>`
   (the model‑specific feature flags), ships as:

   ```xml
   <xs0:movieZoom>false</xs0:movieZoom>
   <xs0:movieRecZoomSlow>false</xs0:movieRecZoomSlow>
   ```

   `dsc.xsb` reads both `movieZoom` and `movieRecZoomSlow` as symbols. The H3 ships
   `movieZoom=false`. The native modules (`dscUtil.so`, `libpro*.so`, …) expose **no**
   movie‑zoom gating in their symbols — they just execute zoom/sensor commands — which places
   the decision in the app layer that reads this flag.

## The fix

Set `movieZoom` to `true` (optionally `movieRecZoomSlow` to `true` as well). `SystemInfo.xml`
is a normal file on the `/usr` vfat partition, which service mode mounts `rw,sync`. Editing it
is a FAT file write — no raw‑flash programming — and it persists across reboots.

- `movieZoom=true` — enables optical zoom during recording (the actual fix; confirmed working).
- `movieRecZoomSlow=true` — companion flag seen on sibling models: run the zoom **slowly**
  during recording (quieter motor, less abrupt framing). Optional; try it if the default speed
  is too loud/abrupt.

## Caveats / honest unknowns

- Confirmed on one DSC‑H3. `movieZoom=true` alone was enough there.
- Side effects are inherent to the hardware: the zoom motor can be picked up by the mic, and
  AE/AF may re‑converge during the move. That is almost certainly *why* Sony disabled it.
- `SystemInfo_initial.xml` (reset default) does not contain `movieZoom`, and the `/boot`
  backup blobs don't reference it; the runtime source is
  `/usr/dsc/app/systemData/SystemInfo.xml`. Whether a factory reset re‑writes it was not
  exhaustively tested — keep your backup.
