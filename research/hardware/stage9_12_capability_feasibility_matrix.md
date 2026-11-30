# Stages 9–12 Capability Unlock, Non-Invasive Enhancement & Final Feasibility Verdict — Sony DSC-W730

Synthesizes all evidence gathered across Stage 1 (`9-834-709-11` pp. 1–6), Stage 2/3 (`EV-001`, `EV-002`, `EV-014`, `EV-015`), Stage 4 (`DSC00478–486`, `MAH00477.MP4`), Stage 5 (`EV-026`, `PMHOME` audit), and Stage 6 (`stage6_acquisition_feasibility.md`).

---

## Stage 9: Feature Modification Feasibility Matrix

| Target Capability | Hardware Reality | Firmware / Protocol Constraint | Verdict & Feasibility |
|---|---|---|---|
| **RAW Capture (`.ARW` / `.DNG`)** | **Hardware capable in DRAM (`CONFIRMED`):** 12-bit pixel bus `D0–D11` feeds `IC2001` (`CA_AD02–AD13`) and MCP DDR (`IC2301`). | Standard PTP has empty `CaptureFormats = []` & `ImageFormats = [0x3801]` (`JPEG` only); no public `W730` firmware dump/loader exists (Stage 6). | **Low / Blocked** *(Requires custom firmware code injection)* |
| **Variable Optical Aperture** | **Hardware-locked (`DISPROVEN`):** Optical module has only a 2-step **ND filter** (`f/3.3` open / `f/8.0` ND at `4.5 mm`), **no** multi-blade iris diaphragm (`L3` p.6 & Sony specs). | Cannot synthesize intermediate mechanical iris blades (`f/4.0`, `f/5.6`, `f/11`) in software. | **Impossible** *(Physical optics limit)* |
| **Manual Shutter / ISO Limits** | Mechanical leaf shutter (`MSHUT±` via `IC402`) + CCD TG (`R2J20071DNS`) span `1/1600 s` – `2 s`; sensor `ISO 80–3200`. | `Program AE` caps user shutter indirectly via `±2 EV` up to `1 s` (`DSC00486`), reserving `2 s` for `iAuto`. Zero PTP `0x50xx` camera control props exist (`EV-015`). | **Low (`Firmware-Gated`)** |
| **JPEG Quality / Bitrate Unlock** | Hardware Milbeaut JPEG engine (`4 bpp` target). | Stage 4 (`DSC00478–484`) proves `DQT = 1` across almost all 64 coefficients (`~5.5–6.0 MB`) is **already active** by default; only noisy `ISO 3200` `0.6s–1.0s` shots (`DSC00485–486`) throttle quantization to stay <= `6.0 MB`. | **Unnecessary** *(Already near lossless quantization on clean shots)* |
| **Alternate Image Processing / NR Disable** | CCD exhibits high `ISO 800–3200` chroma noise; firmware toggles slow-shutter NR/state (`0x9408[85]`) between `1/80 s` and `0.6 s` (`INFERRED`). | Tunings/ISP curves (`RELC`/RTOS tables) sit locked inside unextracted `IC2301` NAND. | **Blocked** *(Requires NAND dump + RE)* |
| **Video (`1080p` / Higher Bitrate / >15–29m)** | `MB91696AM` silicon includes a Full HD H.264 block (`Main@L4.0`, `has_b_frames=3`, `VPRF` max `20 Mbps` vs actual `11.78 Mbps` `EV-013`). | Sony caps output at `1280×720` (`30p`) and `2 GB` / `~15 min` (Fine) / `~29 min` (`44436391`), likely constrained by 16 MP CCD readout speed/heat (`INFERRED` vs `WX80` CMOS) + product segmentation. | **Blocked / Risky** *(Even with FW, CCD readout/heat limits `1080p`)* |
| **Timelapse & USB Capture Automation** | 8-pin `CN706` (`1-820-333-21`) carries USB + AV/detect (`pinoutguide`), lacking Sony Multi-Terminal `S2` shutter pin. | PTP (`054C:078C`) omits `0x100E` (`InitiateCapture`) (`EV-015`). Zero built-in intervalometer exists. | **Impossible over USB (`DISPROVEN`)**; **High via external mechanical trigger** |
| **Hidden Menus / Region Unlock** | Self-Diagnosis (`C:xx`/`E:xx`) exists (`CONFIRMED`); `VOLUMEID.IND` & static `CHECK_CODE_II` (`EV-008`, `EV-026`) track serial IDs. | No verified `W730` service button menu exists (`UNKNOWN`); factory adjustment requires HASP/service protocol (`RSK-02`, `RSK-03`). | **Uncertain / Gated** |
| **Custom Scripts / Firmware (`CHDK`/`PMCA`)** | Monolithic Milbeaut `MB91696A` RTOS (no Android, no `CXD41xx` Linux, zero PlayMemories). | Zero Sony/community firmware updates or unpackers exist (`Stage 6`); `OpenMemories`/`PMCA-RE` incompatible (`DISPROVEN`). | **Blocked (`Stage 6`)** |

---

## Stage 10: Safe Non-Invasive Capability Enhancements (`HIGHEST PRACTICAL VALUE`)
All improvements below carry **zero bricking risk** and leverage verified Stage 4–5 hardware characteristics:
1. **PC Multi-Frame Alignment & Stacking (Simulated RAW / High-SNR Workflow):** Because Stage 4 proved normal stills already save at minimal JPEG quantization (`DQT = 1` across low/mid frequencies at `ISO 80–400`), shooting `5–15` frames in **Burst / Continuous Shooting** at base **`ISO 80–100`** and aligning/median-or-mean stacking them in `Siril` / `Hugin` (`align_image_stack`) + `ImageMagick` / `Photoshop` cleanly suppresses CCD read noise and boosts effective dynamic range without firmware mods.
2. **Maximizing Dynamic Control Under Factory Limits:**
   - Use **`Program AE (P)`** with locked **`ISO 80`** + Spot/Center metering + **`EV -0.3` to `-0.7`** outdoors to preserve CCD highlights and prevent `iAuto` from boosting ISO or shifting `1/30` shutter to `ISO 400+`.
   - Use **`P` `+2.0 EV` + `ISO 3200`** (`DSC00486` pattern) to force up to `1.0 s` exposure intentionally; rely on **`iAuto` / `Twilight`** only when `2.0 s` slow shutter is strictly needed (`CONFIRMED` spec).
   - Extract the embedded **`1440×1080` `MPImage2`** frame directly if fast social/preview exports are needed (`exiftool -b -PreviewImage`).
3. **Zero-Mod Mechanical Timelapse Rig:** Because USB PTP shutter control is `DISPROVEN`, build an external **tripod-rail micro-servo / Arduino/RP2040 intervalometer** pressing the physical shutter button, optionally paired with external `5 V` battery-eliminator/USB power (`[USB Power Supply]`) once half-press wake/auto-power-off timing is bench-tested.
4. **Video Bitrate & Post-Processing:** `MAH00477.MP4` already records clean `11.78 Mbps` `Main@L4.0` H.264 with `48 kHz` `120.5 kbps` AAC audio — focus post-work on optical stabilization/de-noising rather than trying to push `20 Mbps` `VPRF` limits.

---

## Stage 11 & Stage 12 Final Engineering Verdict
- **Stage 11 (`Experimental Modifications`):** **STRICTLY LOCKED** — zero flash/EEPROM/vendor USB writes are authorized on your camera while Stage 6 has no non-destructive full NAND backup and recovery method (`RSK-01`, `RSK-02`).
- **Stage 12 (`Long-Term Custom Firmware Feasibility`):** On current evidence, developing custom firmware for the **Sony Cyber-shot DSC-W730** is **NOT realistically feasible without sacrificial hardware** (`donor SY-1005 PCB` for `H9YA1GA1` BGA chip-off dump + `9-834-709-11` pp. `7–26` schematics + clean-room Milbeaut `RELC`/ARM reverse engineering). The camera is a closed Fujitsu Milbeaut CCD appliance whose strongest safe gains come from **Stage 10 external hardware + multi-frame computational photography**, unless you deliberately choose to acquire full schematics and a spare `SY-1005` donor board.
