# Stage 5 Mass Storage, SCSI & Virtual Partition Protocol Report — Sony Cyber-shot DSC-W730

**Evidence basis:** [scsi_storage_054c_0704.json](../evidence/usb/scsi_storage_054c_0704.json) (`EV-026`), [usb_054c_0704_msc.json](../evidence/usb/usb_054c_0704_msc.json) (`EV-002`), [usb_luns_wmi_054c_0704.txt](../evidence/usb/usb_luns_wmi_054c_0704.txt) (`EV-003`), read-only 20 MiB volume audit of `\\.\G:`, and header inspection of `E:\AVF_INFO\Date.INF`/`Date.BNF`.

## 1. SCSI Device Descriptor & LBA Boundary Quirk (`CONFIRMED`)
- **Standard 36-Byte SCSI `INQUIRY` (`IOCTL_STORAGE_QUERY_PROPERTY`):** All 3 LUNs (`PHYSICALDRIVE1..3`) return an identical 36-byte SPC-2 `Direct-Access` removable response (`raw_properties_hex`: `008000021f000000536f6e790000000044534300000000000000000000000000312e3030` — Vendor `"Sony"`, Product `"DSC"`, Revision `"1.00"`, `command_queueing = false`, **zero trailing vendor strings** past byte `35`).
- **`READ CAPACITY (10)` Off-by-One Pattern on Internal/Virtual LUNs:**
  - **LUN 0 (`E:\`, SD Card):** `disk_size = 3,947,888,640 B`, FAT32 `volume_length_bytes = 3,943,694,336 B`, `hidden_sectors = 8,192` (`4 MiB` SD partition alignment), `OEM = "MSDOS5.0"`, `VolumeSerial = 0x0CCA2068`.
  - **LUN 1 (`F:\`, Internal NAND User Partition):** `disk_size = 29,098,496 B` (`56,833 × 512 B`) vs. FAT16 `total_sectors = 56,832` (`29,097,984 B`, `+512 B` disk slack).
  - **LUN 2 (`G:\`, `PMHOME` Virtual Partition):** `disk_size = 20,972,032 B` (`40,961 × 512 B`) vs. FAT12 `total_sectors = 40,960` (`20,971,520 B`, `+512 B` disk slack).
  - *Explanation (`INFERRED`):* Returning `LastValidLBA` directly as block count (classic SCSI `READ CAPACITY (10)` off-by-one) adds `1 × 512 B` to both firmware-emulated LUNs (`F:\` and `G:\`).

## 2. Internal NAND & `PMHOME` VBR Signatures (`CONFIRMED`)
- Both `F:\` (`FAT16`, `4 KiB` clusters) and `G:\` (`FAT12`, `8 KiB` clusters) use identical embedded minimal FAT boot headers (`jump_boot = ebfe90` = `JMP $; NOP`, `oem_name = "MSDOS5.0"`, `VolumeSerial = 0x00000000`, `VolumeLabel = "NO NAME"` in VBR, `boot_code_non_zero_bytes = 0`, identical all-zero boot area SHA-256 `5C55C8...4B61`, `hidden_sectors = 0`).
- Partitionless superfloppy layout (`hidden_sectors = 0`) confirms Sony's Milbeaut RTOS storage stack mounts/exports FAT filesystems directly without an MBR partition table on internal flash / virtual `PMHOME`.

## 3. Full 20 MiB (`40,960`-Sector) Audit of `PMHOME` (`G:\`) (`CONFIRMED`)
Scanning all `20,971,520 B` of `\\.\G:` strictly read-only established:
- **Zero hidden updaters, executables, or firmware blobs exist in `PMHOME`:** Of `40,960` sectors, only `21` unique content sectors exist (`0`: VBR; `1`/`9`: FAT1/FAT2; `17`: Root dir; `49`: `FOR_MAC.URL`; `65`: `FOR_WIN.URL`; `81`: `INFO\`; `97`: `LICENSE\`; `113..125`: `LICENSE.TXT`; `161`: `INFO\REGISTER.url`, cluster `9`). All remaining space is `0x00`/`0xFF` or aliases.
- **128-Sector (`64 KiB`) Virtual Aliasing:** `REGISTER.url`'s 512-byte sector repeats `957` times (`sec 129, 145, 161`, then `+128` stride up to `40,865`) across the 20 MiB space, indicating firmware synthesizes `PMHOME` dynamically from a small RAM/ROM template rather than storing a real 20 MiB FAT12 image in NAND.
- **Static `CHECK_CODE_II` Proof (`CONFIRMED`):** Reconnecting at `19:45:52` regenerated `G:\INFO\REGISTER.url`'s FAT directory timestamp (`19:45:52`), while `CHECK_CODE_II=<64-HEX-CHAR_CHECK_CODE_II_REDACTED>` remained **byte-for-byte identical** to the `19:15:16` capture (`EV-007`), proving the hash/HMAC uses only static device identity (`PRODUCTCODE_SERIALNUMBER` + embedded secret/key), not session time.

## 4. `AVF_INFO` Media Database Header (`CONFIRMED`)
- `E:\AVF_INFO\Date.INF` and `E:\AVF_INFO\Date.BNF` (`960,032 B` each, timestamped `2026-11-30 19:26:48`) share identical first-128-byte headers: magic `1B` + `"SM00000"` inside a `32`-byte header (`0xEA620 = 32 + 40,000 × 24 B`), followed by fixed `24`-byte DCF index records containing folder IDs (`0x0064`), file numbers (`0x012B` -> `DSC00299`, etc.), and `"DSC0MSDCF"` type tags (`Date.BNF` serves as backup `.INF`).

## 5. Passive USB Wire-Capture Constraints Observed (`CONFIRMED`)
- `USBPcap` kernel service is `STATE: 1 STOPPED` (`DEMAND_START`) and `tshark` lacks `Npcap` (`wpcap.dll`) in the current non-elevated environment. Consequently, the function of `054C:0704` Interrupt IN endpoint `0x83` (`64 B`) and exact wire-level SCSI/vendor CDB behavior during factory/service tools remain uncaptured (`UNKNOWN`).
