# Stage 6 Firmware Acquisition Feasibility Report — Sony Cyber-shot DSC-W730

**Gate Decision:** **STOP / GATE STAGE 7 & STAGE 11** on the user's sole working unit. No safe, reversible software firmware read path currently exists (`CONFIRMED` across USB user modes; `UNKNOWN` for NDA/service-gated hardware methods).

## Acquisition Vector Evaluation

| Vector | Finding & Primary Evidence | Risk | Verdict |
|---|---|---|---|
| **1. Official Sony Firmware Updates** | Sony `dsc-w730/downloads` hosts zero `.exe`/`.dat`/`.bin` updaters (`firmware_assessment.md`). `ma1co/fwtool.py` (`devices.yml`) lacks `MB91696A`. | Safe | **Exhausted (`CONFIRMED` None)** |
| **2. USB User `PTP/MTP` (`054C:078C`)** | Raw `0x1001 GetDeviceInfo` (`EV-015`) returns `"FUJITSU PTP Extensions"` (`MTP 0.96`), `17` object/storage read ops (`0x1001..0x101B`, `0x9801..0x9805`), and zero vendor/debug/memory opcodes (`[]`). | Safe | **Blocked (`CONFIRMED` Not Supported)** |
| **3. USB User `Mass Storage` (`054C:0704`) & `PMHOME`** | 3 LUNs expose 36-B SPC-2 `INQUIRY` (`EV-026`). `F:\` is user `FAT16` partition (`27.75 MiB`), and all `40,960` sectors of `G:\` (`PMHOME`, `20 MiB`) hold only `21` unique URL/OpenSSL license sectors + fill/aliases ([msc_storage_protocol_report.md](../protocols/msc_storage_protocol_report.md)). Firmware partitions are hidden. | Safe | **Exhausted (`CONFIRMED` Hidden)** |
| **4. USB Factory `senser` / Adjustment Software** | Sony adjustment utilities historically use vendor USB mode (`054C:0336` in `PMCA-RE` `senser.py`) guarded by proprietary authentication (`HASP`). `DSC-W830` (`MB91` family) fails `senser.py` with USB timeouts (`#703`, `#719`). No `W730` read exploit is verified. | `High` (`RSK-03`) | **Blocked / Unsafe (`UNVERIFIED`)** |
| **5. SD Card Auto-Loader / Service Scripts** | Zero public `W630`/`W730`/`W830` SD update or script mechanisms exist (unlike Canon `diskboot.bin` / `CHDK`). | `Moderate` | **Unlikely (`DISPROVEN` in public RE)** |
| **6. Schematic UART / JTAG (`9-834-709-11` pp. 7–26)** | Only Pages `1–6` of `9-834-709-11` (`DSC-W730_L3`) are archived publicly; Pages `7–26` (full board schematics & test pads) + `LEVEL 2 Service Note` remain unacquired. Even if UART TX/RX exists on `SY-1005`, boot logs rarely expose raw NAND dump without a boot shell. | `High` (`RSK-05`, `RSK-06`) | **Blocked Pending Full Schematic (`UNKNOWN`)** |
| **7. Chip-Off BGA Extraction (`IC2301` `H9YA1GA1GHMYAR2YM`)** | Physically desoldering `IC2301` BGA MCP and reading NAND in an external programmer guarantees a raw binary dump — at unacceptable risk of killing the sole working camera (`RSK-01`). | **Destructive** | **Rejected on Primary Unit (Donor `A-1903-145-A` Only)** |

## Non-Destructive Escalation Conditions
Stage 7 (`Ghidra` / `Binwalk` / `RELC` static analysis) should only be unblocked if one of these occurs cleanly:
1. Full `DSC-W730` Level 3 pages `7–26` (`9-834-709-11`) or Level 2 Service Note are obtained legally and verify a passive, voltage-checked read-only UART console or documented diagnostic readout.
2. A **sacrificial donor `SY-1005` (`A-1903-145-A`) PCB** or verified third-party NAND dump becomes available, preserving your working camera completely untouched.
