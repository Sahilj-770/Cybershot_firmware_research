# Research Log — Sony Cyber-shot DSC-W730

Chronological log of verified desk findings, environment audits, and open hypotheses.

---

## [R-001] 2026-11-30 — Sony DSC-W730 Official Specifications & Feature Bounds
- **Source Tier:** Tier 2 (Official Sony specifications & Help Guide `44436391`)
- **Key Findings:**
  - `DSC-W730` (announced Jan 2013) has a 16.1 MP 1/2.3" (`6.17 × 4.55 mm`) Super HAD CCD sensor and Carl Zeiss Vario-Tessar 8× zoom lens (`4.5–36 mm`, `f/3.3–6.3`), marketed as using a **BIONZ** image processor (`CONFIRMED`).
  - Aperture uses a **2-step ND filter** (`F3.3 / F8.0` at wide) (`CONFIRMED`).
  - Shutter speed bounds: `2" – 1/1,600 s` (`iAuto`), `1" – 1/1,600 s` (`Program Auto`) (`CONFIRMED`).
  - Still ISO: `Auto / 80 / 100 / 200 / 400 / 800 / 1600 / 3200`; Movie ISO locked to `Auto` (`CONFIRMED`).
  - Movie recording: MP4 (H.264/MPEG-4 AVC + AAC): `1280×720 Fine` (~9 Mbps, capped at ~15 min / 2 GB), `1280×720 Standard` (~6 Mbps), `640×480` (~3 Mbps); continuous shooting cap ~29 min (`CONFIRMED`).
  - No native RAW, no manual `M`/`A`/`S` modes, no intervalometer/timelapse (`CONFIRMED`).
  - Internal storage ~27 MB + SD/SDHC/SDXC & Memory Stick Duo (`CONFIRMED`).
  - Official Sony `dsc-w730/downloads` portals publish **zero user-installable firmware updates** (`CONFIRMED`).

## [R-002] 2026-11-30 — Sony DSC-W730 Level 3 Service Manual (`9-834-709-11`) Silicon Discovery
- **Source Tier:** Tier 1 (Official Sony Service Manual Level 3, Ver. 1.0 2012.11, Pages 1–6) + Tier 4 (Sony OEM parts cross-reference)
- **Key Findings:**
  - Main PCB is **`SY-1005`** (`A-1903-145-A`), sensor flex is **`DOC-6005`** (`A-1903-144-A`), with secondary boards `RL-1003` (`A-1903-142-A`, holding `BT900` RTC cell), `MA-1004`, `MM-1002`, and `SW-1002` (`CONFIRMED`).
  - **`IC2001` (`6-718-350-01`)** is **Fujitsu `MB91696AEBGL-G-K2ERE1`**, **not** a Sony `CXD41xx`/`CXD900xx` BIONZ SoC (`CONFIRMED`). Per Fujitsu's Feb 8, 2011 `MB91696AM` announcement, the 6th-gen Milbeaut `MB91696` uses dual ARM cores (up to 288 MHz) + 216 MHz ISP + Full HD H.264 codec (`STRONGLY SUPPORTED` for family; exact Sony `MB91696AEBGL` sub-core stepping/clock requires datasheet/binary verification).
  - **`IC2301`** is **SK Hynix `H9YA1GA1GHMYAR2YM`** NAND+DDR MCP wired to `IC2001` (`NAND_*` + `DDR_*` lines on Block Diagram Page 6) (`CONFIRMED`; exact die capacities `UNKNOWN`).
  - **`IC402` (`6-716-760-01`)** is **Renesas `R2J30503LG`** (Renesas H8-core OIS/lens/shutter/ND driver) paired with `SE403` `GSU-X370D/N` gyro (`CONFIRMED`).
  - **`DOC-6005` `IC001` (`6-716-806-01`)** is **Renesas `R2J20071DNS`**, positioned between `CCD IMAGER` (`D0-D11`, `HD`, `VD`, `SSI/SCK/SEN`, `GEN_TG_CLK`) and `IC2001`'s `CA_AD02-AD13` front-end bus (`CONFIRMED` on Block Diagram & Parts List; exact internal AFE vs. power split `UNKNOWN` until schematics 7–26 are reviewed).
  - Supporting `SY-1005` ICs: `MB44C027PW-G-ERE1` (`6-718-605-01`, PMIC), `IDT6P40195NBG8` (`6-718-290-01`, clock gen + `X101` 38 MHz), `MM3404A28URE` (`6-715-211-01`), `PST8422RL` (`6-718-376-01`), `MAX146...` (`IC051`), `MAX776...` (`IC052`), `X2002` 32.768 kHz (`CONFIRMED`, except truncated `MAX146`/`MAX776` suffixes).

## [R-003] 2026-11-30 — Compatibility & Community RE Survey
- **Source Tier:** Tier 6–8 (`ma1co/fwtool.py`, `OpenMemories`, `Sony-PMCA-RE`, `ExifTool`, `op-co.de`)
- **Key Findings:**
  - `DSC-W730` is absent from `fwtool.py` (`devices.yml`) and `OpenMemories-Framework` (`Cameras.md`); `CXD`/`Android` PMCA apps and `FDAT` updaters do **not** apply (`DISPROVEN` for W730 compatibility).
  - `Sony-PMCA-RE` issues `#703` & `#719` show `DSC-W830` failing `senser` service mode with USB timeout (`GenericUsbException`) (`CONFIRMED`).
  - `ExifTool` `Sony.pm` decodes Sony MakerNotes from `DSC-W730`, grouping `Tag9402` (`0x0e 0x00`) with `DSC-W650/W690/H90` (`CONFIRMED`).
  - `DSC-W630` (`9-834-628-11`) shares `IC2001` (`6-718-350-01` `MB91696AEBGL-G-K2ERE1`), `IC2301` (`H9YA1GA1...`), and `IC2002` (`PST8422RL`), while differing in PMIC (`MB44C022PW` vs. `MB44C027PW`) (`CONFIRMED`).
  - `DSC-W710` service manual covers product exchange / accessories only rather than Level 3 board repair (`CONFIRMED`).
  - Prior art on Milbeaut `MB91696` + Fujitsu `RELC` compression exists in Georg Lukas's `op-co.de` Samsung `WB200F/WB250F/WB800F` research (`CONFIRMED` as architectural reference only — firmware is non-transferable).

## [R-004] 2026-11-30 — Stage 0 Host Environment Audit
- **Source Tier:** Tier 3 (Direct local system verification)
- **Key Findings:** Verified Windows 11 Build `26300`, `23.29 GB` RAM, `109.84 GB` free disk, Python `3.14.3` + `.venv`, Java `21.0.9`, `ExifTool 13.64`, `ImHex 1.38.1`, `Wireshark 4.6.10.0`, `USBPcap 1.5.4.0`, `UsbTreeView 4.8.0`, `UsbDk 1.0.22`, `FFmpeg 9.0.1`, `7-Zip 26.04`, `WSL2` (`docker-desktop` only). See [environment.md](environment.md).

## [R-005] 2026-11-30 — Live Physical USB Observation: Charging/Bus-Powered Mode (`054C:0831`)
- **Source Tier:** Tier 3 (Direct physical camera USB hub descriptor dump `EV-001` + Windows `oem20.inf`)
- **Key Findings:**
  - When connected via USB while powered OFF, our physical DSC-W730 enumerated as **`USB\VID_054C&PID_0831\<USB_SERIAL_REDACTED>`** (`bcdUSB 0x0200` **Full Speed**, `bcdDevice 0x0100`, `iManufacturer="Sony"`, `iProduct="USB Bus-powered Device"`, `bMaxPower=500 mA`, `Interface 0`: HID `0x03/0x00/0x00`, `bcdHID=0x0111`, 19-byte report descriptor, `Interrupt IN` EP `0x83` 8B @ 1 ms) (`CONFIRMED`).
  - Windows bound `HidUsb` via `C:\Windows\INF\oem20.inf` (`SonyUsbHid.cat`, `8.1.1.2`, 2013-10-15), which sets `EnhancedPowerManagementEnabled=0` for `PID_0831` and sibling Sony charging PIDs (`CONFIRMED`).
  - No `USBSTOR` or `WPD` storage/PTP interfaces are active in this powered-off charging state (`CONFIRMED`). Camera must be powered ON / switched to Playback mode to observe Mass Storage and PTP/MTP enumeration.

## [R-006] 2026-11-30 — Live Physical Observation: Powered-ON Mass Storage (`054C:0704`), 3-LUN Layout & Sample Media
- **Source Tier:** Tier 3 (Direct physical camera USB hub descriptor dump `EV-002`, WMI LUN listing `EV-003`, read-only storage copies `EV-004`–`EV-010`, and `ExifTool`/`ffprobe` dumps `EV-011`–`EV-013`)
- **Key Findings:**
  - Powered ON in Mass Storage mode, the physical DSC-W730 enumerates as **`USB\VID_054C&PID_0704\<USB_SERIAL_REDACTED>`** (`bcdUSB 0x0200` **High Speed**, `bcdDevice 0x0100`, `iManufacturer="Sony"`, `iProduct="DSC-W730"`, `bMaxPower=500 mA`) (`CONFIRMED`).
  - `Interface 0` reports Mass Storage Bulk-Only Transport (`0x08/0x06/0x50`) with **3 endpoints**: `0x81` Bulk IN (`512 B`), `0x02` Bulk OUT (`512 B`), and an unexpected **`0x83` Interrupt IN (`64 B`, `bInterval=8`)** (`CONFIRMED` via `raw_hex` `0902270001010080fa0904000003080650000705810200020a0705020200020a07058303400008`).
  - Exposes **3 simultaneous SCSI LUNs** (`USBSTOR\DISK&VEN_SONY&PROD_DSC&REV_1.00\<USB_SERIAL_REDACTED>&0..2`, `FirmwareRevision: 1.00`) (`CONFIRMED`):
    - **LUN 0 (`E:\`, Serial `<USB_SERIAL_LUN0>`, `FAT32`, `3,939,500,032 B`):** 4 GB SD card (`DCIM\100MSDCF\`, `MP_ROOT\100ANV01\`, `AVF_INFO\Date.INF`/`Date.BNF` `960,032 B` each).
    - **LUN 1 (`F:\`, Serial `<USB_SERIAL_LUN1>`, `FAT`, `29,048,832 B`):** ~27.7 MiB internal NAND user partition (`BLTINMEM.IND`, hidden `VOLUMEID.IND` `00 <8-BYTE_BCD_SERIAL_REDACTED>`, `DCIM\100MSDCF\`, `MP_ROOT\100ANV01\`).
    - **LUN 2 (`G:\`, Label `PMHOME`, Serial `<USB_SERIAL_LUN2>`, `FAT`, `20,938,752 B`):** ~20 MB PlayMemories Home partition containing `FOR_WIN.URL`, `FOR_MAC.URL`, dynamically generated `INFO\REGISTER.url` (`PRODUCTCODE_SERIALNUMBER=<PRODUCT_SERIAL_REDACTED>` + 64-hex-char `CHECK_CODE_II`), and `LICENSE\LICENSE.TXT` (OpenSSL + SSLeay dual license 1995–2008).
  - `F:\VOLUMEID.IND` bytes `1..8` in BCD directly match `PRODUCTCODE_SERIALNUMBER` in `G:\INFO\REGISTER.url` (`CONFIRMED`); OpenSSL crypto routines are `INFERRED` to be compiled into camera firmware to generate the 64-hex-char `CHECK_CODE_II` (consistent with SHA-256/HMAC length).
  - Baseline media inspection (`EV-009`..`EV-013`): `MAH00477.MP4` uses `MSNV` QuickTime container (`H.264 Main@L4.0`, `1280×720`, `29.97 fps`, `has_b_frames=3`, actual video bitrate `11.78 Mbps` vs metadata `9 Mbps` Avg / `20 Mbps` Max; `AAC-LC 48 kHz stereo 120.5 kbps`); `DSC00001.JPG` / `DSC00476.JPG` are `4608×3456` `YCbCr4:2:2` `MPF0` dual-JPEG files embedding ~720–738 KB preview `MPImage2` frames and `Meta Version: THm211000000000` with Sony MakerNote blocks `0x9400..0x940e` (`CONFIRMED`).

## [R-007] 2026-11-30 — Live Physical Observation: `PTP/MTP` Mode (`054C:078C`) & Fujitsu PTP Stack
- **Source Tier:** Tier 3 (`EV-014` USB descriptor dump + `EV-015` WPD & raw ISO 15740 `0x1001 GetDeviceInfo` capture)
- **Key Findings:**
  - In `PTP/MTP` mode, the DSC-W730 enumerates as `VID 0x054C` / `PID 0x078C` (High Speed `480 Mbps`, `Interface 0`: Still Image `0x06/0x01/0x01`), sharing the same 3-endpoint pipe addresses (`0x81` Bulk IN, `0x02` Bulk OUT, `0x83` Interrupt IN `bInterval=9`) and exposing **only** `s30001` (SD card DCF storage) while hiding internal NAND and `PMHOME` (`CONFIRMED`).
  - Raw `0x1001 GetDeviceInfo` (`0x2001 OK`, `227 B`) identifies `VendorExtensionDesc = "FUJITSU PTP Extensions"` (`0x00000006`, `MTP 0.96`), `Manufacturer = "customer"`, `Model = "Sony Digital Still Camera"`, `SerialNumber = "0123456789  "` — confirming Fujitsu Milbeaut PTP firmware SDK lineage on our physical hardware (`CONFIRMED`).
  - `OperationsSupported` lists `17` read/browse operations (`0x1001`–`0x101B`, `0x9801`–`0x9805`) and `WPD_COMMAND_MTP_EXT_GET_SUPPORTED_VENDOR_OPCODES` returns `[]`; `Sony-PMCA-RE` (`0x9201`–`0x9209`), remote capture (`0x100E`), and camera properties (`0x50xx`) are absent in user PTP mode (`DISPROVEN` for standard PTP). See `research/protocols/ptp_protocol_report.md`.

## [R-008] 2026-11-30 — Stage 4 Imaging Pipeline, Dynamic DQT, MakerNote & MP4 Box Forensics
- **Source Tier:** Tier 3 (`EV-016`–`EV-025`, `EV-009`/`010`/`013`, `analysis/binaries/jpeg_forensics_stage4.json`)
- **Key Findings:**
  - Across `DSC00478`–`DSC00486`, the firmware applies per-shot adaptive JPEG `DQT` scaling within a ~`6.0 MB` target budget (`DQT=1` all-ones on `DSC00484` `4.40 MB`, up to `[2..16]`/`[2..13]` on noisy `0.6s`/`1.0s` `ISO 3200` shots `DSC00485`/`486`), embedding `1440×1080` `YCbCr4:2:2` `MPImage2` previews (`0` trailing bytes after final `EOI`) (`CONFIRMED`).
  - Decrypted `0x9400`–`0x940e` (`cipher = (plain^3)%249` for `<249`) reveals `0x9404` `iAuto` vs `Program AE` flags, `0x9400` `ISO 3200` threshold bytes, and `0x9408[85]` + `357+` telemetry bytes activating between `1/80 s` and `0.6 s` (`INFERRED` slow-shutter NR/dark-frame state) (`CONFIRMED` deltas).
  - `MAH00477.MP4` contains `uuid PROF` (`FPRF`/`APRF`/`VPRF` declaring `9 Mbps` avg / `20 Mbps` max H.264 `Main@L4.0`) and `USMT/MTDT` boxes, encoding `11.78 Mbps` VBR with fixed 15-frame IDR GOPs and `has_b_frames=3` (`CONFIRMED`). See `research/hardware/stage4_media_pipeline_report.md`.

## [R-009] 2026-11-30 — Stage 5 Mass Storage SCSI Descriptor, FAT VBR, `PMHOME` 20 MiB & `AVF_INFO` Audit
- **Source Tier:** Tier 3 (`EV-026` storage/VBR JSON, read-only 20 MiB `\\.\G:` audit, `E:\AVF_INFO` header read)
- **Key Findings:**
  - All 3 SCSI LUNs report the exact 36-byte SPC-2 `INQUIRY` (`Sony` / `DSC` / `1.00`) with zero trailing vendor bytes (`CONFIRMED`).
  - `F:\` (`FAT16`, `29,097,984 B`) and `G:\` (`FAT12`, `20,971,520 B`) use partitionless `eb fe 90` (`MSDOS5.0`, all-zero boot area, `0x00000000` serial) VBRs and expose `+512 B` physical disk slack (`56,833` / `40,961` blocks) consistent with a `READ CAPACITY(10)` off-by-one (`CONFIRMED` sizes, `INFERRED` cause).
  - Full 20 MiB read-only audit of `PMHOME` (`G:\`) confirms zero hidden executables or firmware binaries (`21` unique sectors + `0x00`/`0xFF` + `957` `128`-sector aliases of `REGISTER.url`), proving `PMHOME` is synthesized dynamically from a small template; `CHECK_CODE_II` stays identical across reconnects (`CONFIRMED`).
  - `E:\AVF_INFO\Date.INF`/`Date.BNF` (`960,032 B`) store mirrored `"SM00000"` headers (`32 B`) + fixed `24 B` records (`40,000`-slot DCF index) (`CONFIRMED`). Live `USBPcap` packet trace could not run non-elevated (`USBPcap.sys` `STOPPED`, `Npcap` missing). See `research/protocols/msc_storage_protocol_report.md`.

## [R-010] 2026-11-30 — Stage 6 Acquisition Gate & Stages 9–12 Capability / Custom Firmware Verdict
- **Source Tier:** Cumulative synthesis of Tiers 1–3 (`DSC-W730_L3` pp. 1–6, Sony specs, `EV-001`–`EV-026`) + community prior art (`Sony-PMCA-RE` `054C:0336`, `op-co.de` `MB91696`/`RELC`)
- **Key Findings:**
  - **Stage 6 Gate (`CONFIRMED`):** Zero public firmware updates, read-only Fujitsu PTP (`078C`), standard 36-B MSC + 20 MiB synthesized `PMHOME` (`0704`), unverified/HASP-gated `senser` (`054C:0336`), missing `9-834-709-11` pp. 7–26 schematics, and destructive `IC2301` BGA chip-off requirement keep Stage 7 and Stage 11 cleanly gated (`research/firmware/stage6_acquisition_feasibility.md`).
  - **Stages 9–12 Verdict (`CONFIRMED` / `DISPROVEN`):** Continuous aperture control (`f/3.3`/`f/8.0` 2-step ND only), USB PTP tether/intervalometer (`CaptureFormats=[]`), and PMCA compatibility are `DISPROVEN`; normal JPEG `DQT=1` quantization is already near-lossless (`EV-016`–`EV-024`); practical zero-risk enhancements sit in Stage 10 multi-frame ISO `80` stacking, exposure tuning, and external mechanical intervalometry (`research/hardware/stage9_12_capability_feasibility_matrix.md`).

## [R-011] 2026-11-30 — Breakthrough Forensics: MakerNote Telemetry (`0x9401`/`0x9408`), H.264 `SEI` Check, & `ISO 3200` Long-Exposure Pipeline Defect
- **Source Tier:** Tier 3 (Offline binary/pixel/FFT analysis on `EV-009` and `EV-016`–`EV-024` via updated `scripts/jpeg_forensics.py` and `scripts/w730_stage10_enhance.py`)
- **Key Findings:**
  - **H.264 Bitstream (`MAH00477.MP4`) (`CONFIRMED`):** Parsed `avcC` (`014d4028...`, `PPS` `28ee3c80` = **CABAC** entropy coding) and all `417` video frames (`NAL` counts: `389` non-IDR, `28` IDR, `445` SEI, `417` AUD). All `445` `SEI` packets are strictly standard `buffering_period` (`0600...`) and `pic_timing` (`0601...`); hidden Sony `MDPM`/telemetry inside H.264 `SEI` Type `5` is `DISPROVEN` for this clip.
  - **Decoded `0x9401` / `0x9408` / `0x3000` Internal ISP Telemetry (`CONFIRMED` fields):**
    - `0x9401[0xa20:0xa24]` stores duplicate big-endian `int16` gain words in `-256 * log2(ISO/100)` (`Q8.8`) units, proving `iAuto` uses continuous sub-stop gain behind rounded EXIF labels (`DSC00478` EXIF `200` = `gain -297` -> `223.48`; `DSC00479` EXIF `250` = `gain -317` -> `235.9`; `DSC00480` EXIF `80` = `gain +85` -> `79.44`; `DSC00481..484` = `0/-256/-512/-1280` -> `100/200/400/3200`).
    - `0x9401[0xa34:0xa36]` counts `1/30 s` VD ticks (`0` for `1/80 s`, `1` for `1/30 s`, `19` for `0.6 s`, `30` for `1.0 s`), `[0x100:0x163]` holds an `11x9` byte matrix whose sum collapses from `7727` (`ISO 80–400`, corner `68`) to `2860` (`ISO 3200`, corner `8`, center `128`), and `0x9408[0x55]` flips `0 -> 1` on `0.6 s/1.0 s` (`long_exp_mode_0x55`), populating `[88:108]`/`[120:160]` and altering `[664:698]`.
  - **Challenged Imaging Conclusions & `ISO 3200` Long-Exposure Defect (`CONFIRMED`):**
    - Horizontal `Cb/Cr` gradient is `<0.5x` vertical across all shots (`4:2:2` subsampling limit), and clean `ISO 80–400` shots carry `<1.5%` FFT energy above `0.5` Nyquist.
    - When `0x9408[0x55] == 1` (`DSC00485` `0.6 s` & `DSC00486` `1.0 s` at `ISO 3200`), high-frequency FFT energy above `0.5` Nyquist in a `1024x1024` center crop measures `6.07%` (`DSC00485`), isolated `>40 DN` spikes jump to `2,235–2,722` (vs `29` at `ISO 80`; only `17` exact-coordinate overlaps between `485` and `486`, showing ~99% stochastic amplified high-ISO noise rather than a pure fixed hot-pixel map), Green shadows crush to `0` (`4.55%` / `2.79%` zeros), and `R`/`B` retain a `+16.6..+18.7 DN` magenta pedestal below `Y = 35` while midtones remain within `~2 DN`.
  - **Stage 10 `restore-lowlight` Remediation (`CONFIRMED` benchmark):** Added telemetry-driven `restore-lowlight` subcommand (`removegrain=2`, `fftdnoiz sigma=10`, `chromanr=18`, adaptive `colorbalance rs=-0.055:gs=0.048:bs=-0.062`) to `scripts/w730_stage10_enhance.py`. Verified on `DSC00485.JPG` (`analysis/binaries/DSC00485_restored_preview.jpg`): `spikes>40` `2236 -> 0`, `HP_MAD` `5.19 -> 1.92`, `HF(>0.5Nyq)` `6.07% -> 1.07%` (at `sigma=12`), `G==0` `4.55% -> 0.00%`, and `Y<35` `R-G / B-G` `+16.62/+17.89 -> -1.00/-1.10`.

## [R-012] 2026-11-30 — `EXP-006` Dark Floor, Hot-Pixel Persistence & Mode-Gating Verification (`DSC00487`–`DSC00502`)
- **Source Tier:** Tier 3 (Direct controlled camera captures `EV-027`–`EV-042`)
- **Key Findings:**
  - **Zero-Light `ISO 3200` Dark Floor Confirmed:** Where `ISO 80 1.0 s` (`DSC00487/498`) reads `[0.0, 0.0, 0.0]` (`BR_ROI`), `ISO 3200 1.0 s` (`DSC00489–491`, `493–497`) exhibits an internal magenta dark pedestal (`[22.2–29.8, 8.4–10.4, 30.1–35.5]`, `R-G = +13.8..+19.4`, `B-G = +21.7..+25.1`, `10–17%` `G==0`); `ISO 800 1/4 s` (`DSC00492`, `mode55=0`) already shows milder `BR` `[2.2, 0.7, 5.6]` bias.
  - **Firmware Defect-Pixel Mapping Works (`CONFIRMED`):** `3-frame` `ISO 3200` dark mean (`489–491`) vs `5-frame` burst mean (`493–497`) shares `0` persistent spikes at `>20 DN` (and `1` in bottom half at `>15 DN`); temporal `5-frame` averaging alone drops unlit-ROI `sp>15` from `14,613` to `6`, proving single-frame `>40 DN` outliers are stochastic noise rather than unmapped dead pixels.
  - **MakerNote State Separation & Bugfix (`CONFIRMED`):** `0x9401` `11x9` weight grid collapses `7727 -> 2860` at `ISO 800 1/4 s` (`DSC00492`, `mode55=0`) as well as `1.0 s ISO 80` (`DSC00487/498`, `mode55=1`). Updated `_needs_shadow_neutralize` in `scripts/w730_stage10_enhance.py` to require both `long_exp_mode_0x55 == 1` and `effective_iso >= 1600`, calibrated `colorbalance` (`-0.045 / +0.044 / -0.064`), and validated `stack-burst` + `restore-lowlight --sigma 5` (`R-G=-0.77, B-G=+1.54, HP_MAD 4.28 -> 0.38`).
