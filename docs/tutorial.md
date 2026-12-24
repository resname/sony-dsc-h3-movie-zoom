# Tutorial — enable optical zoom during movie recording (DSC‑H3)

Step‑by‑step, for a human on a Linux machine (or Linux VM with the camera passed through via
USB). You will: (1) open a root shell on the camera over USB, (2) make a full flash backup,
(3) change one config value, (4) test, and keep a one‑command way back.

> ⚠️ Your own risk. Do the **backup** step and keep it off the camera. The camera's unique
> calibration data can't be recreated without Sony's service tools.

## 0. Prerequisites

- Linux with Python 3 and libusb. A charged battery in the camera (USB alone may not power it).
- A Memory Stick (Duo) in the camera with a few hundred MB free, FAT‑formatted. **The backup is
  written to this card**, then copied to your PC.
- [Sony‑PMCA‑RE](https://github.com/ma1co/Sony-PMCA-RE):

  ```bash
  git clone https://github.com/ma1co/Sony-PMCA-RE.git
  cd Sony-PMCA-RE
  pip install -r requirements.txt
  ```

- USB access: run the tool with `sudo`, or install a udev rule so your user may talk to the
  camera:

  ```bash
  echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="054c", MODE="0660", GROUP="plugdev", TAG+="uaccess"' \
    | sudo tee /etc/udev/rules.d/60-sony-senser.rules
  sudo udevadm control --reload
  ```

## 1. Open the camera's service shell

Connect the camera in **mass‑storage** mode (the normal "USB connect" mode). Then:

```bash
./pmca-console.py serviceshell
```

The camera switches into *service (senser) mode* — its USB id changes `054c:02f9 → 054c:02a9`
and it reconnects. PMCA lands you at a `>` prompt (its platform shell). Type:

```
shell
```

You are now at the camera's own root shell, e.g. `/ #` (BusyBox / ash, Linux 2.6.11).

**Gotchas**
- In service mode the camera **ignores its buttons**. If it ever stops responding, **pull the
  battery** for ~5 s to cold‑reset, then start again from step 1.
- Many BusyBox applets must be called as `busybox <name>` (e.g. `busybox md5sum`).

## 2. Full flash backup (do not skip)

Mount the Memory Stick and dump every partition to it with checksums:

```sh
mkdir -p /tmp/card
mount -t vfat /dev/ms1 /tmp/card        # Memory Stick, first partition

# whole-NAND partition table (for reference)
dd if=/dev/nflasha of=/tmp/card/H3_ptable.bin bs=1024 count=8

# each real partition
for p in 1 2 3 5 6 11 12; do
  dd if=/dev/nflasha$p of=/tmp/card/H3_p$p.bin bs=65536
  busybox md5sum /tmp/card/H3_p$p.bin
done

# the specific file we will edit
cp /usr/dsc/app/systemData/SystemInfo.xml /tmp/card/SystemInfo.orig.xml
busybox md5sum /tmp/card/SystemInfo.orig.xml

sync
busybox umount /tmp/card
```

Now `exit` the shell and `exit` PMCA, power‑cycle the camera back to mass‑storage mode, and
**copy the `H3_*.bin` and `SystemInfo.orig.xml` files off the card to your PC.** Verify the
md5sums match. Keep this backup safe — it is your only way back if something goes wrong.

> Tip: verifying a backup is trustworthy — read each partition twice and compare md5sums, and
> re‑read the files after a remount. Individual partitions are stable; a whole‑device image can
> vary run‑to‑run because the live vfat partitions change, which is why this guide backs up
> per‑partition.

## 3. Apply the mod

Re‑enter the service shell (step 1). Back up the target file, edit the one value, write it back:

```sh
F=/usr/dsc/app/systemData/SystemInfo.xml
mkdir -p /tmp/card && mount -t vfat /dev/ms1 /tmp/card
cp $F /tmp/SI.orig
cp $F /tmp/card/SystemInfo.orig.xml          # extra backup on the card

busybox sed 's|<xs0:movieZoom>false</xs0:movieZoom>|<xs0:movieZoom>true</xs0:movieZoom>|' \
  /tmp/SI.orig > /tmp/SI.mod

# sanity: the two differ, and the new one shows "true"
busybox md5sum /tmp/SI.orig /tmp/SI.mod
busybox sed 's/></>\n</g' /tmp/SI.mod | busybox grep movieZoom

# write it back
chmod u+w $F
mv /tmp/SI.mod $F
sync

# confirm
busybox sed 's/></>\n</g' $F | busybox grep movieZoom     # -> <xs0:movieZoom>true</xs0:movieZoom>
busybox umount /tmp/card
```

(Optional, if the zoom is too fast/loud while recording: also change
`<xs0:movieRecZoomSlow>false</xs0:movieRecZoomSlow>` to `true` the same way.)

`exit` the shell and PMCA, then **power‑cycle the camera** (so it boots the normal camera app
and re‑reads the config).

## 4. Test

Disconnect USB. Turn the camera on, set the mode dial to **Movie**, start recording, and work
the **W/T zoom lever** during recording. The lens should now zoom **optically** (you'll hear/see
the lens move), where before only digital zoom was available.

Expect the zoom motor to be faintly audible on the soundtrack, and exposure/focus to re‑adjust —
normal for optical zoom during video.

## 5. Undo (restore)

Re‑enter the service shell and put the original file back:

```sh
F=/usr/dsc/app/systemData/SystemInfo.xml
mkdir -p /tmp/card && mount -t vfat /dev/ms1 /tmp/card
chmod u+w $F
cp /tmp/card/SystemInfo.orig.xml $F      # the backup you made in step 2/3
sync
busybox sed 's/></>\n</g' $F | busybox grep movieZoom     # -> ...false...
busybox umount /tmp/card
```

Power‑cycle. You're back to stock. (If you ever need the full flash back, the `H3_pN.bin`
images can be written back with `dd if=/tmp/card/H3_pN.bin of=/dev/nflashaN bs=65536` — but
writing partitions is the risky path; prefer the single‑file restore above.)
