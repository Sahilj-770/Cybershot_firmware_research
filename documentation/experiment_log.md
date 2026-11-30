# Experiment Log — Sony Cyber-shot DSC-W730

All experiments must be logged with the structured template below. Do not execute write operations, arbitrary vendor USB commands, or hardware probing without explicit risk review.

---

## EXP-000: Host Windows 11 Environment & Toolchain Verification
- **Objective:** Verify OS, Python runtime, installed USB/binary/metadata tools, and storage before creating workspace `.venv` or installing any new software.
- **Hypothesis:** Windows 11 host already contains core Python, Java, and USB/metadata tools, avoiding redundant installations.
- **Evidence supporting hypothesis:** Preliminary tool path hints from prior session checks.
- **Hardware/software requirements:** Windows 11 PowerShell read-only system queries (`Get-CimInstance`, `winget list`, `pip list`, `wsl --list`). No camera attached.
- **Risk assessment:** `Safe` — read-only local OS queries plus isolated `.venv` creation.
- **Pre-experiment baseline:** Empty workspace `<WORKSPACE_ROOT>`.
- **Procedure:** Audited OS/RAM/disk, checked `PATH`, `winget list`, `choco list`, `pip` packages, Java/WSL status, and created `.venv`.
- **Expected result:** Accurate inventory of installed vs. missing tools.
- **Actual result:** Confirmed Python `3.14.3`, Java `21.0.9`, Git `2.53.0`, `ExifTool 13.64`, `ImHex 1.38.1`, `Wireshark 4.6.10.0`, `USBPcap 1.5.4.0`, `UsbDk 1.0.22`, `UsbTreeView 4.8.0`, `FFmpeg/FFprobe 9.0.1`, `7-Zip 26.04`; confirmed Ghidra and Ubuntu WSL2/Binwalk are absent; `.venv` initialized cleanly.
- **Analysis:** Stages 2–4 can be executed without installing any additional desktop applications.
- **Conclusion:** Passed; environment baseline established in [environment.md](environment.md).
- **Confidence:** `CONFIRMED`
- **Follow-up:** Proceed to Stage 1 desk-research validation, then plan Stage 2 (`EXP-001`).

---

## EXP-001: Stage 2/3 Passive USB Enumeration — Powered-Off / Charging State
- **Objective:** Passively observe how our physical Sony DSC-W730 enumerates on Windows 11 upon initial USB cable connection without touching drivers or sending vendor commands.
- **Hypothesis:** When connected powered OFF with `USB Power Supply = On`, the camera either draws power silently or enumerates a minimal USB charging/HID profile distinct from Mass Storage/PTP.
- **Evidence supporting hypothesis:** Windows Device Manager showed `USB\VID_054C&PID_0831\<USB_SERIAL_REDACTED>` (`HIDClass`, `BusDesc = USB Bus-powered Device`) governed by `C:\Windows\INF\oem20.inf` (`SonyUsbHid.cat`, `DriverVer 10/15/2013, 8.1.1.2`).
- **Hardware/software requirements:** Unmodified DSC-W730 connected via UC-E6 USB cable, Windows PowerShell `Get-PnpDevice`, and read-only `scripts/usb_descriptor_probe.py` (Windows USB Hub `DeviceIoControl`).
- **Risk assessment:** `Safe` — strictly passive OS/hub descriptor read; zero camera writes, zero driver swaps, zero vendor opcodes.
- **Pre-experiment baseline:** No Sony Mass Storage (`USBSTOR`) or `WPD` device previously registered on this laptop.
- **Procedure:**
  1. Verified `scripts/usb_descriptor_probe.py --test` self-test passed.
  2. Ran `Get-PnpDevice -PresentOnly` and `Get-PnpDeviceProperty` against `054C:0831`.
  3. Inspected `C:\Windows\INF\oem20.inf`.
  4. Dumped Device, Configuration, Interface, HID, Endpoint, and String descriptors via Windows USB Root Hub IOCTLs to `evidence/usb/usb_054c_0831_charging.json` (`EV-001`).
- **Expected result:** Complete USB descriptor capture for the initial connected state.
- **Actual result:** Camera enumerated as **USB 2.0 Full Speed** (`bcdUSB 0x0200`, `bMaxPacketSize0 = 64`), `VID 0x054c`, `PID 0x0831`, `bcdDevice 0x0100`, `iManufacturer = "Sony"`, `iProduct = "USB Bus-powered Device"`, `iSerialNumber = "<USB_SERIAL_REDACTED>"`, `bMaxPower = 500 mA`, `Interface 0`: HID `0x03/0x00/0x00` (`bcdHID 0x0111`, `wReportDescriptorLength = 19`), `Interrupt IN` EP `0x83` (`8 bytes`, `bInterval = 1`). No `USBSTOR` or `WPD` interfaces exposed while powered off.
- **Analysis:** `PID 0x0831` is the DSC-W730's dedicated USB charging / bus-powered HID state (`oem20.inf` disables Selective Suspend via `EnhancedPowerManagementEnabled = 0`). Storage and PTP/MTP interfaces remain offline until the camera is powered ON / switched to Playback mode.
- **Conclusion:** Charging-state USB identity (`054C:0831`) and `500 mA` bus-power negotiation are confirmed safely with zero bricking risk.
- **Confidence:** `CONFIRMED`
- **Follow-up:** Proceed to `EXP-002`: power camera ON (Playback mode) to capture `Mass Storage` and `PTP/MTP` USB descriptors and collect baseline SD/internal media files read-only.

---

## [COMPLETED] EXP-002A: Stage 2/3 Powered-ON Mass Storage (`054C:0704`), 3-LUN Filesystem & Sample Media Baseline
- **Objective:** Power the DSC-W730 ON into Mass Storage mode, passively capture its USB descriptors and SCSI LUN layout (`E:\`, `F:\`, `G:\`), and copy non-personal baseline system/media artifacts read-only into `evidence/`.
- **Hypothesis:** Powering ON / entering Playback mode will transition the device from `054C:0831` Full-Speed HID to a Hi-Speed (`480 Mbps`) Sony Mass Storage (`0x08`) PID exposing internal flash and SD media.
- **Evidence supporting hypothesis:** Sony Help Guide (`44436391`) instructs entering Playback mode for computer connection; WMI/USBSTOR conventions expect removable storage LUNs.
- **Hardware/software requirements:** Physical DSC-W730 powered ON by user, `scripts/usb_descriptor_probe.py`, Windows WMI/PowerShell (`Get-Volume`/`Get-CimInstance`), `ExifTool 13.64`, `FFprobe 9.0.1`.
- **Risk assessment:** `Safe` — read-only mounting, directory/file reads, standard USB descriptor IOCTLs, and hash-verified copies only; no personal JPEGs copied.
- **Pre-experiment baseline:** `EV-001` (`054C:0831` charging capture).
- **Procedure:**
  1. Powered ON connected DSC-W730 into Mass Storage mode.
  2. Ran `.\.venv\Scripts\python.exe .\scripts\usb_descriptor_probe.py --vid 054C --out .\evidence\usb\usb_054c_0704_msc.json`.
  3. Enumerated mounted SCSI LUNs (`Get-Volume` / WMI) to `evidence/usb/usb_luns_wmi_054c_0704.txt`.
  4. Copied read-only virtual/internal/system files (`PMHOME` `FOR_MAC.URL`, `FOR_WIN.URL`, `LICENSE.TXT`, `REGISTER.url`; internal NAND `VOLUMEID.IND`) and sample video (`MAH00477.MP4`/`.THM`), plus read-only metadata JSONs (`DSC00476` & `MAH00477`) into `evidence/` (`EV-002`..`EV-013`).
- **Actual result:**
  - Enumerated as `VID 0x054c`, `PID 0x0704` (`bcdDevice 0x0100`, High Speed `480 Mbps`, `iProduct="DSC-W730"`, `iSerialNumber="<USB_SERIAL_REDACTED>"`, `500 mA`), Interface 0 `0x08/0x06/0x50` with 3 endpoints (`0x81` Bulk IN `512 B`, `0x02` Bulk OUT `512 B`, unexpected `0x83` Interrupt IN `64 B`).
  - Exposed 3 simultaneous SCSI LUNs (`USBSTOR\DISK&VEN_SONY&PROD_DSC&REV_1.00`): `E:\` (4 GB SD `FAT32`), `F:\` (~27.7 MiB internal NAND `FAT`), and `G:\` (`PMHOME` ~20 MB `FAT`).
  - Confirmed `F:\VOLUMEID.IND` (9 B) BCD bytes `1..8` match `G:\INFO\REGISTER.url` `PRODUCTCODE_SERIALNUMBER` (`<PRODUCT_SERIAL_REDACTED>`), `G:\LICENSE\LICENSE.TXT` contains an OpenSSL/SSLeay license, `MAH00477.MP4` records H.264 Main@L4.0 (`has_b_frames=3`, `11.78 Mbps` actual vs `9 Mbps` Avg metadata tag), and JPEGs embed `MPF0` dual-JPEG previews.
- **Analysis:** Camera dynamically exposes a 3-LUN composite storage topology in Mass Storage mode and generates `REGISTER.url` + `CHECK_CODE_II` dynamically on USB connection (`30-11-2026 19:15:16`). The unexpected `0x83` Interrupt IN endpoint in `0x50` BOT mode warrants follow-up passive trace analysis.
- **Conclusion:** Confirmed Mass Storage USB identity (`054C:0704`), 3-LUN storage architecture, OpenSSL presence hypothesis, and baseline media container characteristics safely without writing to camera storage.
- **Confidence:** `CONFIRMED` for observed USB descriptors, LUN layout, file hashes, and media metadata; `INFERRED` for OpenSSL's use in `CHECK_CODE_II`.
- **Follow-up:** Execute `EXP-002B` (`PTP/MTP` mode capture + controlled Stage 4 JPEG test sweep).

## [COMPLETED] EXP-002B: Stage 2/3/5 PTP/MTP Mode Enumeration (`054C:078C`), Raw `0x1001 GetDeviceInfo` & Controlled JPEG Collection
- **Objective:** Capture powered-ON `PTP/MTP` USB descriptors, read WPD/MTP properties & ISO 15740 `GetDeviceInfo (0x1001)`, and copy the controlled test JPEG sweep read-only into `evidence/photos/`.
- **Hypothesis:** `PTP/MTP` mode would enumerate as USB Class `0x06/0x01/0x01` under a dedicated PID and reveal whether Sony `0x92xx` PMCA/tether opcodes exist.
- **Evidence supporting hypothesis:** Sony Help Guide (`44436391`) & Mass Storage `054C:0704` (`0x83` Interrupt endpoint reuse).
- **Hardware/software requirements:** Physical DSC-W730 switched to `PTP/MTP` after safe Mass Storage eject, `scripts/usb_descriptor_probe.py`, `scripts/wpd_ptp_probe.ps1`, Windows WPD (`Shell.Application`).
- **Risk assessment:** `Safe` — read-only descriptor IOCTLs, WPD properties, `WPD_COMMAND_MTP_EXT_GET_SUPPORTED_VENDOR_OPCODES`, standard ISO 15740 `0x1001 GetDeviceInfo`, and `CopyHere` still downloads only.
- **Pre-experiment baseline:** `EV-002` (`054C:0704` Mass Storage capture).
- **Procedure:**
  1. Safely ejected `054C:0704` and reconnected DSC-W730 in `PTP/MTP` mode after capturing `DSC00478`–`DSC00486` test JPEGs.
  2. Ran `usb_descriptor_probe.py --vid 054C --out .\evidence\usb\usb_054c_078c_ptp.json` (`EV-014`).
  3. Ran `scripts\wpd_ptp_probe.ps1 -SelfTest` and `-VidFilter 054C -AllowDefaultOpen -ReadDeviceInfo -Out .\evidence\usb\wpd_054c_078c_ptp.json` (`EV-015`). *(Note: initial run with `GENERIC_READ` failed `SendCommand` with `E_ACCESSDENIED` `0x80070005` because Microsoft `WpdMtp` restricts the entire `MTPX` extension category on `GENERIC_READ` handles.)*
  4. Copied `DSC00478.JPG`–`DSC00486.JPG` read-only via Windows WPD `Shell.Application` into `evidence/photos/` (`EV-016`–`EV-024`) with SHA-256 verification.
- **Actual result:**
  - Enumerated as `VID 0x054c`, `PID 0x078c` (`bcdDevice 0x0100`, High Speed `480 Mbps`), `Interface 0` `0x06/0x01/0x01` with identical 3-EP addresses (`0x81` Bulk IN `512 B`, `0x02` Bulk OUT `512 B`, `0x83` Interrupt IN `64 B`, `bInterval=9`).
  - Only `s30001` (`Removable storage` SD card, `DCF`) is exposed; internal NAND and `PMHOME` are suppressed.
  - Raw `0x1001 GetDeviceInfo` (`0x2001 OK`, `227 B`) returned `VendorExtensionDesc="FUJITSU PTP Extensions"` (`0x00000006`, `MTP 0.96`), `Manufacturer="customer"`, `SerialNumber="0123456789  "`, `CaptureFormats=[]`, `ImageFormats=["0x3801"]`, `DevicePropertiesSupported=["0xD407"]`, and `17` standard/MTP read opcodes (`0x1001..0x101B`, `0x9801..0x9805`) with zero vendor opcodes (`[]`).
- **Analysis:** Directly confirms Fujitsu Milbeaut PTP firmware SDK lineage on our physical unit and proves Sony PMCA (`0x9201`–`0x9209`), PTP shutter capture (`0x100E`), and LiveView are absent in standard PTP mode.
- **Conclusion:** All 3 USB personalities (`0831` Charging HID, `0704` MSC, `078C` PTP) are now documented. Full details in `research/protocols/ptp_protocol_report.md`.
- **Confidence:** `CONFIRMED` for USB/PTP descriptors & opcodes; `DISPROVEN` for standard PTP remote capture / Sony PMCA.
- **Follow-up:** Complete Stage 4 media forensics (`EXP-003`) and consider optional passive `USBPcap` observation of `054C:0704` Mass Storage (`0x83` Interrupt EP / SCSI `INQUIRY`).

## [COMPLETED] EXP-003: Stage 4 Controlled Still & Video Container/MakerNote Forensic Analysis
- **Objective:** Extract ExifTool JSON, walk MPF dual-JPEG markers and DQT tables, decrypt/diff Sony MakerNote binary blocks (`0x9400`–`0x940e`, `0x3000`), and inspect `MAH00477.MP4` QuickTime atoms.
- **Hypothesis:** Controlled exposure/ISO/mode variations will reveal encoder rate control rules and identify hardware pipeline flags in Sony MakerNote blocks.
- **Hardware/software requirements:** `ExifTool 13.64`, Python `3.14.3` (`.venv`), `scripts/jpeg_forensics.py` (`--test` verified).
- **Risk assessment:** `Safe` — purely offline analysis of read-only files in `evidence/`.
- **Pre-experiment baseline:** `EV-009`–`EV-013`, `EV-016`–`EV-024`.
- **Procedure:**
  1. Generated `evidence/exif/DSC00478_00486_exiftool.json` (`EV-025`) with `ExifTool 13.64`.
  2. Ran `.\.venv\Scripts\python.exe .\scripts\jpeg_forensics.py --test` then analyzed `evidence/photos/DSC004*.JPG` -> `analysis/binaries/jpeg_forensics_stage4.json`.
  3. Walked MP4 boxes of `evidence/video/MAH00477.MP4`.
- **Actual result:** Confirmed content-adaptive per-shot `DQT` rate control targeting `~6 MB` (`1`s across clean `DSC00484` up to `[2..16]/[2..13]` on noisy `0.6s`/`1.0s` `ISO 3200`), dual-JPEG `MPF0` (`4608×3456` + `1440×1080`, `0` trailing bytes), Sony mod-`249` cubic cipher (`(p^3)%249`) on `0x94xx`, `0x9404` `iAuto` vs `Program AE` flags, `0x9400` `ISO 3200` markers, `0x9408[85]`/`[88..]` slow-shutter transition between `1/80 s` and `0.6 s`, and MP4 `uuid PROF` (`VPRF 9/20 Mbps` bounds vs `11.78 Mbps` `15`-frame GOP H.264 `Main@L4.0`) + `USMT/MTDT`.
- **Analysis:** Firmware already uses aggressive adaptive quantization (minimal compression loss on normal scenes), placing IQ limits in sensor processing/NR and absence of RAW output. Full analysis in `research/hardware/stage4_media_pipeline_report.md`.
- **Conclusion:** Core Stage 4 imaging & video characterization complete.
- **Confidence:** `CONFIRMED` for observed structures, DQT variation, cipher inversion, and byte deltas; `INFERRED` for `0x9408[85]` mapping to slow-shutter NR/dark-frame state.
- **Follow-up:** Progress to Stage 5 (`054C:0704` SCSI/`AVF_INFO`) and Stage 6 (`9-834-709-11` pp. 7–26 / UART/service feasibility).

## [COMPLETED] EXP-004: Stage 5 Mass Storage SCSI Descriptor, FAT VBR, `PMHOME` 20 MiB & `AVF_INFO` Audit
- **Objective:** Inspect cached SCSI `INQUIRY` / disk geometry across `PHYSICALDRIVE1..3`, parse Sector 0 FAT VBRs (`E:`, `F:`, `G:`), audit all `40,960` sectors of `PMHOME` (`G:\`), re-verify `REGISTER.url` determinism, inspect `AVF_INFO` headers, and check `USBPcap` availability.
- **Hypothesis:** `F:\` and `G:\` VBRs and `G:\`'s 20 MiB contents will reveal whether internal partitions come from an embedded RTOS formatter and whether `PMHOME` hides any binaries, updaters, or residual data.
- **Hardware/software requirements:** DSC-W730 connected in `Mass Storage` (`054C:0704`), `scripts/scsi_storage_probe.py`, Python `3.14.3` (`.venv`), `USBPcapCMD.exe`, `tshark.exe`.
- **Risk assessment:** `Safe` — read-only `IOCTL_STORAGE_QUERY_PROPERTY` (`access=0`), `GENERIC_READ` on `\\.\G:`/`\\.\F:` Sector 0 & `G:\` factory disk only; no writes or user data cluster reads.
- **Pre-experiment baseline:** `EV-002`, `EV-003`, `EV-006`, `EV-007`.
- **Procedure:**
  1. Ran `scripts/scsi_storage_probe.py --test` and captured `evidence/usb/scsi_storage_054c_0704.json` (`EV-026`).
  2. Re-read `G:\INFO\REGISTER.url` at `19:45:52` and compared `CHECK_CODE_II` against `EV-007` (`19:15:16`).
  3. Audited all `40,960` sectors (`20,971,520 B`) of `\\.\G:` (`PMHOME`) read-only via `GENERIC_READ`.
  4. Inspected the first `128 B` of `E:\AVF_INFO\Date.INF` & `Date.BNF` (`960,032 B` each) and checked `USBPcap` service / non-admin handle status.
- **Actual result:**
  - All 3 LUNs share identical 36-byte SPC-2 `INQUIRY` (`Sony` / `DSC` / `1.00`, zero trailing bytes); `F:\` (`FAT16`) and `G:\` (`FAT12`) have superfloppy (`hidden_sectors=0`) `eb fe 90` (`MSDOS5.0`, zero boot code, `0x00000000` serial) VBRs and report `+512 B` disk size (`56,833` and `40,961` blocks) due to `READ CAPACITY(10)` `LastLBA` off-by-one.
  - All `20 MiB` of `G:\` (`PMHOME`) contain only `21` unique content sectors plus `0x00`/`0xFF` and `957` `128`-sector cyclic mirrors of `REGISTER.url` (no hidden executables/firmware); `CHECK_CODE_II` is completely static across reconnects.
  - `AVF_INFO\Date.INF` & `Date.BNF` match `"SM00000"` `32 B + 40,000 × 24 B` records; `USBPcap.sys` is `STOPPED` (`DEMAND_START`) without `Npcap`, blocking unprivileged live packet capture.
- **Analysis:** `PMHOME` is purely a firmware-synthesized virtual FAT12 ramdisk/template, while Mass Storage exposes standard 36-byte SPC-2 LUNs with zero unauthenticated vendor strings.
- **Conclusion:** Non-elevated Stage 5 storage & protocol reconnaissance is complete (`research/protocols/msc_storage_protocol_report.md`).
- **Confidence:** `CONFIRMED` for VBRs, `PMHOME` 20 MiB contents, static `CHECK_CODE_II`, `INQUIRY`, and `Date.INF` header; `UNKNOWN` for elevated `USBPcap`/wire behavior on `EP 0x83`.
- **Follow-up:** Advance to Stage 6 (`Firmware Acquisition Feasibility` & `9-834-709-11` schematic gap evaluation) and Stage 9 (`Feature Feasibility Matrix`).

## [COMPLETED] EXP-005: Stage 10 Non-Invasive Media Enhancement Validation
- **Objective:** Implement and validate zero-camera-risk post-processing enhancements (`MPImage2` preview extraction, `vidstab` + `tmix` burst alignment/stacking, and 2-pass `vidstab` + `hqdn3d` video stabilization/denoising) using only Python `.venv` stdlib + installed `FFmpeg 9.0.1` + `ExifTool 13.64`.
- **Hypothesis:** `FFmpeg` `vidstab` + `hqdn3d` + `-c:a copy` can stabilize/denoise `MAH00477.MP4` cleanly while preserving resolution, frame rate, and original AAC audio, and `parse_jpeg_stream` can extract `MPImage2` bit-identically without re-encoding.
- **Hardware/software requirements:** `scripts/w730_stage10_enhance.py`, `FFmpeg/FFprobe 9.0.1`, `ExifTool 13.64`, read-only `evidence/photos/DSC00480.JPG`, `evidence/video/MAH00477.MP4`.
- **Risk assessment:** `Safe` — purely offline reads from `evidence/` writing derived outputs into `analysis/binaries/`.
- **Pre-experiment baseline:** `EV-009` (`MAH00477.MP4`), `EV-018` (`DSC00480.JPG`).
- **Procedure:**
  1. Verified `scripts/w730_stage10_enhance.py --test` (`preview`, `stack-burst`, `enhance-video` synthetic checks).
  2. Extracted `MPImage2` from `evidence/photos/DSC00480.JPG` -> `analysis/binaries/DSC00480_mpimage2_1440x1080.jpg`.
  3. Stabilized/denoised `evidence/video/MAH00477.MP4` -> `analysis/binaries/MAH00477_vidstab_hqdn3d.mp4` and inspected outputs with `ffprobe` and `ExifTool`.
- **Actual result:**
  - `DSC00480_mpimage2_1440x1080.jpg` extracted at exact `741,959` B, `1440×1080` dimensions (`ExifTool` verified).
  - `MAH00477_vidstab_hqdn3d.mp4` encoded cleanly (`1280×720`, `30000/1001` fps H.264 `5,215,570` bps, AAC stream copied at `120,483` bps, exact `13.913900 s`, `9,297,257 B` vs `20,700,835 B` input).
  - `stack-burst` validated cleanly on synthetic 3-frame `64×64` PNG bursts (`--test`); real multi-frame camera burst stacking awaits an identical-scene burst sample set (`ISO 80`).
- **Analysis:** Delivers reversible Stage 10 video stabilization and lossless preview extraction without adding Python dependencies or touching camera firmware.
- **Conclusion:** Stage 10 non-invasive enhancement toolkit is tested and operational.
- **Confidence:** `CONFIRMED` for `--test`, `MPImage2` extraction, and `MAH00477` processing metrics; real-scene burst IQ gain requires a multi-frame static-scene burst capture.
- **Follow-up:** Maintain Stage 7/8/11 safety gates unless complete `9-834-709-11` schematics or a donor `SY-1005` PCB become available.

## [COMPLETED] EXP-006: Dark-Frame Floor, Hot-Pixel Persistence & Static-Burst Benchmark (`DSC00487`–`DSC00502`)
- **Objective:** Measure exact CCD/ISP zero-light dark floor across `ISO 80`, `ISO 800`, and `ISO 3200`, check fixed hot-pixel persistence across independent `1.0 s ISO 3200` frames, verify MakerNote `0x9408[0x55]` / `0x9401` behavior at `1.0 s ISO 80` and `1/4 s ISO 800`, and benchmark 5-frame Stage 10 `stack-burst` vs `restore-lowlight`.
- **Hardware/software requirements:** Unmodified camera in Mass Storage mode (`E:\` read-only copy), `ExifTool 13.64`, `scripts/jpeg_forensics.py`, `scripts/w730_stage10_enhance.py`, host Python `numpy`/`PIL`.
- **Risk assessment:** `Safe` — optical captures with `Program AE`, read-only USB copy into `evidence/photos/exp006/`.
- **Procedure:**
  1. Copied `DSC00487`–`DSC00502` (`EV-027`–`EV-042`) read-only from `E:\DCIM\100MSDCF\`, verified SHA-256 and ExifTool metadata (`487–488`: `ISO 80 1 s`; `489–491`: `ISO 3200 1 s`; `492`: `ISO 800 1/4 s`; `493–497`: 5× `ISO 3200 1 s`; `498–502`: 5× `ISO 80 1 s`).
  2. Evaluated 3-frame dark mean (`489–491`) vs 5-frame burst mean (`493–497`), unlit bottom-right quadrant (`rows 2300..3400, cols 2300..4550`, where `ISO 80 == [0,0,0]`), MakerNote fields, and `stack-burst` + `restore-lowlight`.
- **Actual result:**
  - `TL_256` showed a mild external room/stray-light corner signal scaling with gain (`ISO 80`: `[3.2,4.3,5.6]` -> `ISO 3200`: `[149.4,144.7,115.8]`, shifting between `489` and `493` `max_abs_block_diff=94.14`), whereas bottom-right (`BR_ROI`) received zero light (`ISO 80 = [0.0,0.0,0.0]`).
  - In `BR_ROI` (`ISO 3200 1.0 s`), zero-light dark floor sits at `[22.2, 8.4, 30.1]` (`R-G=+13.83, B-G=+21.70`, `G==0` `17.4%`); in `489–491` `0` spikes (`>20 DN` mean) overlap with `493–497` (`1` overlap in bottom half at `>15 DN`).
  - `DSC00487/498` (`ISO 80 1.0 s`) also flipped `0x9408[0x55]=1` and `sum11x9=2860` despite `[0,0,0]` unlit shadows, triggering an auto-gating fix in `_needs_shadow_neutralize` to require both `mode55==1` and `effective_iso >= 1600`.
  - Combined `stack-burst` + `restore-lowlight --sigma 5 --neutralize always` on `493–497` reduced full-frame `spikes>40` `822 -> 0`, `HP_MAD` `4.28 -> 0.38`, `BR_ROI` `std` `[9.04,8.37,9.07] -> [3.41,2.50,3.09]`, `G==0` `17.4% -> 0.0%`, and shadow bias `+13.83/+21.70 -> -0.77/+1.54`.
- **Confidence:** `CONFIRMED`.

---

## Experiment Template (Copy for Future Runs)
```markdown
## EXP-XXX: <Title>
- **Objective:**
- **Hypothesis:**
- **Evidence supporting hypothesis:**
- **Hardware/software requirements:**
- **Risk assessment:** Safe | Low | Moderate | High | Destructive
- **Pre-experiment baseline:**
- **Procedure:**
- **Expected result:**
- **Actual result:**
- **Analysis:**
- **Conclusion:**
- **Confidence:** CONFIRMED | STRONGLY SUPPORTED | INFERRED | SPECULATIVE | UNKNOWN | DISPROVEN
- **Follow-up:**
```
