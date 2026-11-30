# Sony Cyber-shot DSC-W730 — Hardware Reverse-Engineering & Capability Research

An evidence-driven embedded systems reverse-engineering project targeting physical hardware I own: the **Sony Cyber-shot DSC-W730**.

## Current Project State
- **Active Stage:** **Stages 0–6, 9, 10 & 12 COMPLETE** (`Stages 7, 8 & 11 GATED` per Risk Register — zero public binary / no donor PCB)
- **Hardware Contact:** Strictly read-only USB reconnaissance across all 3 operating modes (`054C:0831` Charging HID, `054C:0704` 3-LUN Mass Storage, `054C:078C` `"FUJITSU PTP Extensions"` PTP/MTP); `26` immutable baseline artifacts (`EV-001`–`EV-026`) verified in [evidence_inventory.md](documentation/evidence_inventory.md) with zero writes to camera storage or NVRAM
- **Key Confirmed Findings:**
  - **Silicon (`L3 9-834-709-11`):** `SY-1005` uses **Fujitsu `MB91696AEBGL-G-K2ERE1`** Milbeaut SoC, SK Hynix `H9YA1GA1GHMYAR2YM` NAND+DDR MCP, and Renesas `R2J30503LG` / `R2J20071DNS` ICs — incompatible with Alpha/NEX/PlayMemories (`Sony-PMCA-RE`, `OpenMemories`, `fwtool.py`) and Canon `CHDK` ([architecture_report.md](research/hardware/architecture_report.md)).
  - **USB / Protocols:** PTP `0x1001` exposes `"FUJITSU PTP Extensions"` (`MTP 0.96`), `17` read-only ops, and empty `CaptureFormats` ([ptp_protocol_report.md](research/protocols/ptp_protocol_report.md)); `PMHOME` (`20 MiB`) contains only `21` unique URL/OpenSSL sectors + fill/aliases ([msc_storage_protocol_report.md](research/protocols/msc_storage_protocol_report.md)).
  - **Imaging & Safe Enhancements:** Clean stills already hit `DQT = 1` adaptive quantization; Sony `0x94xx` MakerNotes use `(p^3) % 249` cipher ([stage4_media_pipeline_report.md](research/hardware/stage4_media_pipeline_report.md)). Stage 10 delivers safe `MPImage2` extraction, `FFmpeg` 2-pass `vidstab`+`tmix` stacking, and `720p` stabilization/denoising via [w730_stage10_enhance.py](scripts/w730_stage10_enhance.py) ([stage9_12_capability_feasibility_matrix.md](research/hardware/stage9_12_capability_feasibility_matrix.md)).

## Evidence Classification Scale
All technical claims in this repository are tagged using the project evidence hierarchy:
- `CONFIRMED` — Directly verified in official Sony manuals, service parts lists, hardware measurements, or raw device captures.
- `STRONGLY SUPPORTED` — Corroborated by multiple independent primary/manufacturer sources or sibling-model parts records.
- `INFERRED` — Engineering deduction from confirmed silicon, block diagrams, or sibling architectures; not yet directly measured on our physical unit.
- `SPECULATIVE` — Plausible hypothesis lacking direct hardware/binary confirmation.
- `UNKNOWN` — Currently unverified (e.g., schematic pages 7–26, live USB PID, boot ROM behavior).
- `DISPROVEN` — Contradicted by primary evidence.

## Workspace Layout
| Path | Purpose |
|---|---|
| `research/` | Desk research organized by `hardware/`, `firmware/`, `usb/`, `protocols/`, `service_manuals/`, `datasheets/`, `community_research/`, `sources/` |
| `evidence/` | Immutable original captures (`usb/`, `exif/`, `photos/`, `video/`, `firmware/`, `hardware/`) — **never edit originals** |
| `analysis/` | Working copies and reverse-engineering outputs (`binaries/`, `ghidra/`, `filesystem/`, `memory/`, `protocol/`) |
| `documentation/` | [environment.md](documentation/environment.md), [research_log.md](documentation/research_log.md), [experiment_log.md](documentation/experiment_log.md), [evidence_inventory.md](documentation/evidence_inventory.md), [sources_index.md](documentation/sources_index.md), [risk_register.md](documentation/risk_register.md), [roadmap.md](documentation/roadmap.md), [changelog.md](documentation/changelog.md) |
| `scripts/` & `tools/` | Read-only acquisition/parsing scripts and local tool configs |
| `experiments/` & `backups/` | Per-experiment notes and pre-modification backups |
| `.venv/` | Isolated Python `3.14.3` virtual environment |

## Verified Host Environment (Summary)
- **OS:** Windows 11 Home Single Language (`10.0.26300`, 64-bit), `23.29 GB` RAM, `109.84 GB` free on `C:`
- **Already Installed:** Python `3.14.3`, Git `2.53.0`, Oracle JDK `21.0.9 LTS`, ExifTool `13.64`, ImHex `1.38.1`, Wireshark `4.6.10.0`, USBPcap `1.5.4.0`, UsbDk `1.0.22`, USB Device Tree Viewer `4.8.0`, FFmpeg/FFprobe `9.0.1`, 7-Zip `26.04`, WSL2 (`docker-desktop` only)
- **Deferred (Install Only When Justified):** Ubuntu WSL2 distro + Binwalk v3 (Stage 6/7), Ghidra (Stage 7); Zadig explicitly **avoided** for Stages 2–4
- See [documentation/environment.md](documentation/environment.md) for exact paths and verification output.
