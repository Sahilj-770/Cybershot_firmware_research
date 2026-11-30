# Stage 1 Hardware Architecture Report — Sony Cyber-shot DSC-W730

This report validates all 12 architectural areas requested in Section 1 using primary Sony Level 3 Service Manual (`9-834-709-11`, Ver. 1.0, 2012.11, Pages 1–6), official Sony specifications/help guides, and OEM parts records.

---

## 1. Validation Summary of the 12 Core Architectural Questions

| # | Area | Finding & Evidence | Status |
|---|---|---|---|
| 1 | **Exact Processor ID** | `IC2001` (`6-718-350-01`) = **Fujitsu `MB91696AEBGL-G-K2ERE1`** on `SY-1005` (`A-1903-145-A`) — *not* Sony `CXD41xx`/`CXD900xx` despite Sony marketing calling it "BIONZ". | `CONFIRMED` (`DSC-W730_L3` p.4, Encompass `6-718-350-01`) |
| 2 | **CPU Architecture** | Fujitsu 6th-gen **Milbeaut** (`MB91696` / `MB91696AM` family, Feb 2011) uses **dual ARM cores** (up to 288 MHz) + 216 MHz ISP + H.264 codec in FBGA-385 (65nm CMOS). Exact ARM core sub-type (`ARM9`-class vs `ARM11`) in Sony's `MB91696AEBGL` stepping is NDA-gated. | `STRONGLY SUPPORTED` (family); sub-core `UNKNOWN` |
| 3 | **Firmware Architecture** | Monolithic RTOS firmware image stored in external MCP NAND (`IC2301`), likely wrapped/compressed (e.g., Milbeaut RELC). No public DSC-W730 binary exists. | `INFERRED` |
| 4 | **OS / RTOS** | Not Android and not Sony Linux+µITRON (`CXD41xx`). Milbeaut `MB916xx` cameras typically run proprietary **µITRON / Softune REALOS** or **eCos**. | `INFERRED` |
| 5 | **NAND & RAM Config** | `IC2301` = **SK Hynix `H9YA1GA1GHMYAR2YM`** MCP wired to `IC2001`'s `NAND_*` (`NAND_ALE`, `NAND_XCE`) and `DDR_*` (`DDR_DATA`, `DDR_ADRS`, `DDR_CLK/X`, `DDR_XCAS`, `DDR_BA0`, `DDR_ODT`, `DDR_UDM/LDM`) buses. Exact Gb/MB density split is undocumented publicly. | `CONFIRMED` (chip + buses); density split `UNKNOWN` |
| 6 | **Boot Process** | Internal `IC2001` boot ROM loads initial stage from `IC2301` NAND into MCP DDR; RTC (`BT900`, `X2002` 32.768 kHz) and `IC2002` (`PST8422RL`) reset supervisor sequence startup. | `INFERRED` (reset/RTC `CONFIRMED`, boot ROM flow `UNKNOWN`) |
| 7 | **Firmware Update** | Sony published **zero** consumer firmware updates on `dsc-w730/downloads`. No `.exe`/`FDAT` or documented SD-card updater exists. | `CONFIRMED` (no public update); factory path `UNKNOWN` |
| 8 | **USB Interfaces** | Proprietary 8-pin UC-E6-style `CN706` (`1-820-333-21`); USB 2.0 Hi-Speed (`X101` 38 MHz -> `IC102` -> `GEN_CLK_48MHZ`); VID `0x054C`; supports **Mass Storage** and **PTP/MTP** (`USB Connect Setting`). | `CONFIRMED` (PID & exact descriptor tree pending Stage 3) |
| 9 | **Sensor & Pipeline** | 16.1 MP 1/2.3" Super HAD CCD (`DOC-6005` flex) -> `IC001` (`6-716-806-01`, `R2J20071DNS`) over `D0-D11`, `HD`, `VD`, `SSI/SCK/SEN`, `GEN_TG_CLK` -> `IC2001` `CA_AD02-AD13`, `CA_HD`, `CA_FD`, `GSIU0`. Note lens uses a **2-step ND filter** (`F3.3/F8.0`), not a mechanical multi-blade iris. | `CONFIRMED` (exact `ICX` sensor code & `R2J20071DNS` internal block detail `UNKNOWN`) |
| 10 | **Secondary MCU** | `IC402` (`6-716-760-01`, **Renesas `R2J30503LG`** "Bonobo", H8 core) drives Focus, Zoom, Iris/Meter, ND filter, Mechanical Shutter (`MSHUT_EN/DIR`), and OIS Yaw/Pitch actuators using `SE403` (`GSU-X370D/N`) gyro + Hall sensors, communicating with `IC2001` via SPI (`IC_402_3_SI/SO/SCK`, `XCS_IC_402_3`). | `CONFIRMED` |
| 11 | **Debug Interfaces** | Consumer UI shows Self-Diagnosis codes only; no button-combo service menu is confirmed. Factory alignment uses proprietary USB software (historically HASP-protected). `SY-1005` UART/JTAG test pads are unverified without schematics pp. 7–26. | `UNKNOWN` (pads); button service menu `UNLIKELY/UNCONFIRMED` |
| 12 | **Recovery Mechanisms** | No public recovery loader, SD flash method, or Sony recovery package exists. | `CONFIRMED` (no public path) |

---

## 2. PCB & Component Inventory (`DSC-W730_L3`, Pages 3–6)

### Board Modules
- **`SY-1005`** (`A-1903-145-A`) — Main logic PCB (`IC2001`, `IC2301`, `IC402`, `IC102`, `IC001` PMIC, `IC051`, `IC052`, `IC401`, `IC2002`, `CN703` card slot, `CN706` Multi USB/AV port).
- **`DOC-6005`** (`A-1903-144-A`) — Lens/imager flexible board carrying CCD interface (`IC001` `6-716-806-01`, `Q001`/`Q002` `SUB_CONT`/`RST`, `MIC001`, `CN001`, `CN002`).
- **`RL-1003`** (`A-1903-142-A`) — Aux board housing `BT900` (`1-756-813-11` lithium RTC battery).
- **`MA-1004`** (`1-887-340-11`), **`MM-1002`** (`1-887-073-11`), **`SW-1002`** — Mic/switch/mode-dial flex assemblies (`S001–S011` on `KEY_AD0`, `KEY_AD1`, `MODE_DIAL1`, `XDIRECT_PB`).

### Verified Silicon Table
| Ref | Board | Sony Part No. | Manufacturer / Part | Verified Function |
|---|---|---|---|---|
| `IC2001` | `SY-1005` | `6-718-350-01` | Fujitsu `MB91696AEBGL-G-K2ERE1` | Main Milbeaut SoC (CPU, Camera DSP, AV, Lens/Mode ctrl, USB, SD/MS, LCD, DDR/NAND) |
| `IC2301` | `SY-1005` | *(Not supplied)* | SK Hynix `H9YA1GA1GHMYAR2YM` | MCP combining NAND Flash + Mobile DDR |
| `IC402` | `SY-1005` | `6-716-760-01` | Renesas `R2J30503LG` | Renesas H8-core Lens/Shutter/Iris/ND/OIS driver IC |
| `IC001` | `DOC-6005` | `6-716-806-01` | Renesas `R2J20071DNS` | Sensor-side IC on `DOC-6005` (`D0-D11`, `HD/VD`, `SSI/SCK/SEN`, `GEN_TG_CLK`; public catalogs also list `R2J20071DNS` as a camera power/analog IC — exact internal block mapping needs pp. 7–26) |
| `IC001` | `SY-1005` | `6-718-605-01` | Fujitsu/Infineon `MB44C027PW-G-ERE1` | Multi-channel DC-DC / PMIC (`L001–L008`) |
| `IC102` | `SY-1005` | `6-718-290-01` | IDT `IDT6P40195NBG8` | Clock generator (`GEN_TG_CLK`, `GEN_CLK_48MHZ`) from `X101` `38 MHz` osc |
| `IC401` | `SY-1005` | `6-715-211-01` | Mitsumi `MM3404A28URE` | 2.8V regulator |
| `IC2002` | `SY-1005` | `6-718-376-01` | Mitsumi `PST8422RL` | Voltage detector / system reset (`XSYS_RESET`) |
| `IC051` | `SY-1005` | *(Not supplied)* | Maxim `MAX146...` | Truncated PN on p.4 (`INFERRED`: USB/charging/OVP switch; verify on PCB/schematics) |
| `IC052` | `SY-1005` | *(Not supplied)* | Maxim `MAX776...` | Truncated PN on p.4 (`INFERRED`: secondary PMIC/buck/charger; verify on PCB/schematics) |
| `SE403` | `SY-1005` | *(Not supplied)* | `GSU-X370D/N` | Pitch/Yaw gyro sensor for OIS (`PITCH_AD`, `YAW_AD`) |
| `X101` | `SY-1005` | `1-487-897-11` | Silicon Oscillator `38 MHz` | Reference clock to `IC102` |
| `X2002` | `SY-1005` | `1-781-525-11` | Crystal `32.768 kHz` | RTC clock to `IC2001` |

---

## 3. Signal & Imaging Pipeline (`Page 6 Overall Block Diagram`)
1. **Optical / Sensor Front-End:** Light passes through the 8× Carl Zeiss optics and a 2-position **ND filter** (`ND ±`) + mechanical shutter (`MSHUT ±`) + iris/meter onto the 16.1 MP CCD Imager (`DOC-6005`). `Q001/Q002` (`SUB_CONT`) and `Q2` (`RST`) drive CCD substrate/reset signals.
2. **Digital Pixel Capture:** A 12-bit digital pixel bus (`D0–D11`) plus sync (`HD`, `VD`) feeds `IC2001` front-end balls `CA_AD02–AD13`, `CA_HD`, and `CA_FD`. `IC2001` configures the front-end via SPI (`GSIU0_SO/SCK`, `XCS_FE`).
3. **SoC Processing & Memory:** `IC2001` (`MB91696AEBGL`) processes Bayer/CCD pixel data through the Milbeaut ISP, buffers frames in MCP DDR (`IC2301`), runs JPEG or H.264/AAC encoding, drives the 2.7" LCD (`LCD_B_D0-D7`, `LCD_XVD`, `LCD_XHD`, `LCD_CLK`, `XCS_LCD`), and writes to internal NAND or `CN703` (`SD_D0-D3`, `MSX_D0-D3`).
4. **Actuator Control Loop:** `IC2001` exchanges lens/OIS commands with `IC402` (`R2J30503LG`) over SPI (`IC_402_3_SI/SO/SCK`, `XCS_IC_402_3`, `IC_402_3_INT_REQ`), while `IC402` runs closed-loop focus/zoom sensor readback (`FC_SENS`, `ZM_DC_FG_A/B`), thermistor (`LENS_TEMP`), and gyro/Hall OIS stabilization (`YAW_HALL ±`, `PITCH_HALL ±`).
