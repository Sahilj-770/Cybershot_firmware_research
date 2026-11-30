# Stage 1 Firmware & Boot Assessment — Sony Cyber-shot DSC-W730

## Verified Facts & Classification
- **No Public Sony Firmware Updates (`CONFIRMED`):** Sony's regional `dsc-w730/downloads` pages host **zero** firmware update executables, `.dat` images, or SD-card update instructions.
- **No `fwtool.py` / `OpenMemories` Support (`CONFIRMED`):** `ma1co/fwtool.py` (`devices.yml`) unpacks Sony `FDAT`, `Msfirm`, `DSLR`, and `ASH` containers for `CXD4105/4108/4115/4120/4132/90014/90045` and `MB8AC102`. `DSC-W730` (`MB91696AEBGL`) is entirely unsupported.
- **No Android / PlayMemories Runtime (`CONFIRMED`):** `DSC-W730` lacks Wi-Fi and PlayMemories Camera Apps (`Cameras.md` lists only `CXD4132`/`CXD90014` Android-capable models).
- **Non-Volatile Storage Location (`CONFIRMED` for chip, `INFERRED` for layout):** `IC2301` (`H9YA1GA1GHMYAR2YM`) connects to `IC2001` via `NAND_*` pins (`NAND_ALE`, `NAND_XCE`) and stores both the executable firmware and the camera's ~27 MB user-accessible internal storage (or a dedicated flash partition alongside calibration/NVRAM). *(No discrete external SPI NOR flash IC appears in `SY-1005` Pages 4–5 `< IC >` list, supporting NAND-only boot; unverified without schematics pp. 7–26.)*
- **Operating System (`INFERRED`):** Monolithic RTOS (likely **µITRON / Fujitsu Softune REALOS** or **eCos**) running directly on `MB91696A`'s dual ARM cores.
- **Packaging / Compression (`SPECULATIVE`):** Because `MB91696` is a Fujitsu Milbeaut SoC, internal firmware segments *may* use Fujitsu **RELC** compression (as seen on Milbeaut `MB91696` cameras documented on `op-co.de`), though Sony may use custom wrapping/checksumming.

## Legitimate Acquisition Paths to Evaluate in Stage 6
1. **Official Updates:** Exhausted (`None exist`).
2. **Documented Read-Only USB Interfaces:** Evaluate in Stages 3–5 whether PTP or Mass Storage descriptors expose any benign read-only version strings or device info.
3. **Service Documentation (`9-834-709-11` pp. 7–26 & L2 Service Note):** Check whether Sony documented a legitimate service-mode version readout or UART diagnostic header.
4. **Hardware Acquisition (Gated / Last Resort):** Only after Stage 1–6 prove no software read path exists would passive UART capture or donor-board BGA `H9YA1GA1` extraction even be evaluated—never as an early step on the user's sole working unit.

## Why Blind Modification Is Currently Unacceptable
With **zero public firmware images** and **zero verified recovery/flash tools**, any accidental corruption of NAND (`IC2301`) or calibration NVRAM would permanently brick the camera (`RSK-01`, `RSK-02`).
