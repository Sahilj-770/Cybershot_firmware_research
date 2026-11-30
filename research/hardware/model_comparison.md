# Cross-Model Technical Comparison

Per Project Rule 1 & Section 8, sharing a marketing badge (`BIONZ`), lens, or even an SoC part number does **not** imply firmware or tool compatibility.

## Comparison Matrix

| Attribute | **Sony DSC-W730** *(Target)* | **Sony DSC-W630** *(Closest Verified Silicon Sibling)* | **Sony DSC-W710** *(Co-launched Budget Model)* | **Sony DSC-W830** *(2014 Successor)* | **Sony DSC-WX80** *(2013 CMOS Sibling)* | **Samsung WB200F / WB250F / WB800F** *(Non-Sony Milbeaut Reference)* |
|---|---|---|---|---|---|---|
| **Year** | 2013 | 2012 | 2013 | 2014 | 2013 | 2013 |
| **Main SoC** | **Fujitsu `MB91696AEBGL-G-K2ERE1`** (`6-718-350-01`) (`CONFIRMED`) | **Fujitsu `MB91696AEBGL-G-K2ERE1`** (`6-718-350-01`) (`CONFIRMED`) | **Unknown** (Service manual is Product Exchange only; no L3 board parts) (`CONFIRMED` no L3) | **`MB91`-series MCU** (`IC2001`, `6-718-...` family) (`STRONGLY SUPPORTED`) | **Sony `CXD4132`** (`3× ARM11`, `0x31020021`) (`CONFIRMED`) | **Fujitsu Milbeaut `MB91696` / DRIMe** (`STRONGLY SUPPORTED`) |
| **Main PCB** | `SY-1005` (`A-1903-145-A`) (`CONFIRMED`) | `1-885-...` (`DSC-W630` L2/L3 `9-834-628-11`) (`CONFIRMED` manual ID) | No Sony L3 board service (`CONFIRMED`) | `SY-1035` (`A-2031-808-A`, `9-834-779-11`) (`CONFIRMED`) | Sony CXD board | Samsung Wi-Fi PCB |
| **Memory** | `H9YA1GA1GHMYAR2YM` MCP (`CONFIRMED`) | `H9YA1GA1GHMYAR-2YMR-C` MCP (`CONFIRMED`) | `UNKNOWN` | `UNKNOWN` | Stacked PoP MCP on `CXD4132` (`CONFIRMED` pattern) | Samsung-specific NAND/DRAM |
| **PMIC (`IC001`)** | `MB44C027PW-G-ERE1` (`CONFIRMED`) | `MB44C022PW-G-ERE1` (`CONFIRMED`) | `UNKNOWN` | `UNKNOWN` | Sony CXD-era PMIC | Samsung PMIC |
| **Sensor** | 16.1 MP `1/2.3"` Super HAD CCD (`CONFIRMED`) | 16.1 MP `1/2.3"` Super HAD CCD (`CONFIRMED`) | 16.1 MP `1/2.3"` Super HAD CCD (`CONFIRMED`) | 20.1 MP `1/2.3"` Super HAD CCD (`CONFIRMED`) | 16.2 MP `1/2.3"` Exmor R **BSI-CMOS** (`CONFIRMED`) | CMOS / BSI-CMOS |
| **Lens** | 8× Zeiss `25–200mm` (`f/3.3–6.3`) (`CONFIRMED`) | 5× Zeiss `25–125mm` | 5× Sony `28–140mm` (`CONFIRMED`) | 8× Zeiss `25–200mm` (`CONFIRMED`) | 8× Zeiss `25–200mm` (**shares optics with W730**) (`CONFIRMED`) | 14×–18× Samsung |
| **OS / Firmware** | Monolithic Milbeaut RTOS (`INFERRED`); **0 updates** (`CONFIRMED`) | Monolithic Milbeaut RTOS (`INFERRED`); **0 updates** | Unknown | Monolithic RTOS (`INFERRED`); **0 updates** | **Sony Linux + µITRON** (`FDAT` `0x31020021`) (`CONFIRMED`) | Milbeaut RTOS + RELC (`CONFIRMED` via `op-co.de`) |
| **ExifTool `Tag9402`** | `0x0e 0x00` (with `W650/W690/H90`) (`CONFIRMED`) | `UNKNOWN` | Not in `Tag9402` table | Not in `Tag9402` table | `0x10 0x01` (`CXD4132` group) (`CONFIRMED`) | Samsung MakerNotes |
| **USB / RE Status** | No `PMCA-RE`/`fwtool`; untested live (`CONFIRMED` absent) | No public RE (`CONFIRMED`) | No public RE (`CONFIRMED`) | `Sony-PMCA-RE` `senser` fails w/ USB timeout (`#703`, `#719`) (`CONFIRMED`) | **Supported by `fwtool.py` & `Sony-PMCA-RE`** (`Issue #192`, `updatershell`) (`CONFIRMED`) | Reverse engineered by Georg Lukas (`op-co.de`) |

## Key Engineering Takeaways
1. **Why `DSC-WX80` works with `Sony-PMCA-RE` and `DSC-W730` does not:** Despite launching on the exact same day (Jan 7, 2013) with the exact same 8× Zeiss lens, Sony put its in-house **`CXD4132`** (ARM11 + Linux/µITRON + `FDAT` updater) inside the `WX80` CMOS model, while putting a **Fujitsu `MB91696A`** SoC inside the `W730` CCD model.
2. **Closest Technical Relative (`DSC-W630`):** The `DSC-W630` shares the exact SoC (`6-718-350-01`), MCP (`H9YA1GA1...`), and reset IC (`PST8422RL`), though its PMIC (`MB44C022PW` vs. `MB44C027PW`), lens (5× vs. 8×), and UI/firmware builds differ. Any `DSC-W630` schematic (`9-834-628-11`) is useful **only** as structural context — never assume identical GPIO pins or memory offsets.
3. **Why `DSC-W710` Is Further Divergent:** Although Sony combined `DSC-W710` and `DSC-W730` in one User Guide (`44436391`), Sony's service system treats `DSC-W710` as a non-board-repairable **Product Exchange** unit (`sony_dsc-w710_parts.pdf`), pointing to a separate low-cost/ODM hardware platform.
4. **Milbeaut Prior Art (`op-co.de`):** Georg Lukas's Samsung `WB200F/WB250F/WB800F` research is valuable for learning **Fujitsu `MB91696` + `RELC` firmware conventions**, but Samsung's firmware format, Wi-Fi stack, and update containers do **not** transfer to Sony's `DSC-W730`.
