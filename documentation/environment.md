# Host Environment & Toolchain Audit (Stage 0)

Verified via read-only Windows 11 inspection on `2026-11-30`.

## System Baseline
| Item | Observed Value |
|---|---|
| **OS** | Microsoft Windows 11 Home Single Language (`Version 10.0.26300`, Build `26300`, 64-bit) |
| **Memory** | `23.29 GB` physical RAM |
| **Storage (`C:`)** | `109.84 GB` free / `451.65 GB` total |
| **Workspace Root** | `<WORKSPACE_ROOT>` (repository root) |
| **Package Managers** | `winget` (`AppInstaller`), Chocolatey `v2.7.0` |

## Verified Installed Software & Purpose

### Runtimes & Isolation
- **Python `3.14.3` (64-bit):** `%LOCALAPPDATA%\Programs\Python\Python314\python.exe`
  - Isolated project environment created at `.venv\` (`.\.venv\Scripts\python.exe`). Global site-packages will **not** be modified.
  - Global Python already includes `pyusb==1.3.1`, `pyserial==3.5`, `capstone==5.0.9`, `keystone-engine==0.9.2`, `unicorn==2.1.4`, `cryptography==43.0.3`, `pycryptodome==3.23.0`, `pillow==12.3.0`, `numpy==2.5.3`, `scipy==1.18.1`, `scikit-image==0.26.0`, `ImageIO==2.38.1`. Install into `.venv` only when a script needs specific packages.
- **Git `2.53.0.windows.2`:** `C:\Program Files\Git\cmd\git.exe`
- **Oracle JDK `21.0.9 LTS`:** `C:\Program Files\Common Files\Oracle\Java\javapath\java.exe` (satisfies Ghidra 11/12 requirement when needed in Stage 7).
- **WSL2:** Installed, currently hosting only `docker-desktop` (`Stopped`, v2). No Ubuntu/Debian distro is installed yet.

### USB & Hardware Reconnaissance (Already Installed)
- **USB Device Tree Viewer `4.8.0`** (`UweSieber.UsbTreeView`): `%LOCALAPPDATA%\Microsoft\WinGet\Links\UsbTreeView.exe`
  - *Purpose:* Read-only inspection of `VID`, `PID`, `bcdDevice`, USB device/configuration/interface/endpoint descriptors, and active Windows driver bindings without altering drivers.
- **Wireshark `4.6.10.0`** (`C:\Program Files\Wireshark\Wireshark.exe`, `tshark.exe`) + **USBPcap `1.5.4.0`** (`C:\Program Files\USBPcap\USBPcapCMD.exe`) + **UsbDk `1.0.22`**
  - *Purpose:* Passive USB packet capture during Stage 2–4 connection, mode switching, Mass Storage mount, and PTP enumeration.
- **Driver Policy:** `Zadig` is **not installed** and **must not** be used to overwrite native Windows Mass Storage/MTP drivers in Stages 2–4.

### Metadata & Media Forensics (Already Installed)
- **ExifTool `13.64`** (`OliverBetz.ExifTool`): `%LOCALAPPDATA%\Programs\ExifTool\exiftool.exe` *(not on `PATH`; invoke by full path or add locally in session)*
  - *Purpose:* Extract full EXIF, Sony MakerNotes (`0x9402`, etc.), JPEG quantization/SOF markers, and embedded MP4 atoms in Stage 3.
- **FFmpeg / FFprobe `9.0.1` Essentials:** `%LOCALAPPDATA%\Microsoft\WinGet\Links\ffmpeg.exe`, `ffprobe.exe`
  - *Purpose:* Inspect MP4 container streams, H.264 profiles/levels, GOP structure, bitrates, and AAC audio parameters.

### Binary & Firmware Analysis (Installed vs. Deferred)
- **ImHex `1.38.1`** (`WerWolv.ImHex`, *already installed*): `C:\Program Files\ImHex\imhex-gui.exe`, `imhex.exe` *(not on `PATH`)*
  - *Purpose:* Pattern-language binary parsing, entropy graphs, and hex inspection (`HxD` is unnecessary given `ImHex`).
- **7-Zip `26.04`:** `C:\Program Files\7-Zip` — Archive inspection/extraction.
- **Ghidra (Deferred — NOT installed):** Required only in Stage 7 if a legitimate firmware binary/boot ROM becomes available (`choco install ghidra` or official release zip; JDK 21 is already present).
- **Binwalk v3 + Ubuntu WSL2 (Deferred — NOT installed):** Required only in Stage 6/7 for signature carving and filesystem unpacking (`wsl --install -d Ubuntu` + Rust `binwalk` v3).
- **Logic Analyzer / USB-UART Adapter (Deferred — Hardware Stage 8 only):** Not justified until desk schematics or visual PCB inspection identify candidate low-voltage test pads.
