# Stage 4 Media & Imaging Pipeline Forensic Report — Sony Cyber-shot DSC-W730

**Evidence basis:** Controlled JPEG test sweep `DSC00478.JPG`–`DSC00486.JPG` (`EV-016`–`EV-024`), [DSC00478_00486_exiftool.json](../evidence/exif/DSC00478_00486_exiftool.json) (`EV-025`), [MAH00477.MP4](../evidence/video/MAH00477.MP4) (`EV-009`), [MAH00477.THM](../evidence/video/MAH00477.THM) (`EV-010`), [MAH00477_ffprobe.json](../evidence/exif/MAH00477_ffprobe.json) (`EV-013`), and structured output from [jpeg_forensics.py](../scripts/jpeg_forensics.py) in [jpeg_forensics_stage4.json](../../analysis/binaries/jpeg_forensics_stage4.json).

## 1. Controlled JPEG Test Sweep (`DSC00478.JPG`–`DSC00486.JPG`)

| File | Mode (`Sony:ExposureMode` / `ExifIFD`) | Shutter | Aperture | ISO | Bias | Size (B) | `MPImage1` (B) | `MPImage2` (`1440×1080`, B) | `DQT0[0..5]` Luma |
|---|---|---|---|---|---|---|---|---|---|
| `DSC00478.JPG` | `iAuto` (`On`) / `Auto` | `1/30` | `f/3.3` | `200` | `0` | `6,668,292` | `5,929,855` | `738,437` | `1,1,1,1,1,1` |
| `DSC00479.JPG` | `iAuto` (`On`) / `Auto` | `1/30` | `f/3.3` | `250` | `0` | `6,728,831` | `5,985,862` | `742,969` | `1,1,1,1,1,1` |
| `DSC00480.JPG` | `Program AE` / `Auto` | `1/30` | `f/3.3` | `80` | `0` | `6,213,624` | `5,471,665` | `741,959` | `1,1,1,1,1,1` |
| `DSC00481.JPG` | `Program AE` / `Auto` | `1/30` | `f/3.3` | `100` | `0` | `6,783,938` | `6,034,925` | `749,013` | `1,1,1,1,1,1` |
| `DSC00482.JPG` | `Program AE` / `Auto` | `1/30` | `f/3.3` | `200` | `0` | `6,728,642` | `5,982,895` | `745,747` | `1,1,1,1,1,1` |
| `DSC00483.JPG` | `Program AE` / `Auto` | `1/30` | `f/3.3` | `400` | `0` | `6,537,109` | `5,859,456` | `677,653` | `1,1,1,1,1,1` |
| `DSC00484.JPG` | `Program AE` / `Auto` | `1/80` | `f/3.3` | `3200` | `0` | `4,926,747` | `4,400,116` | `526,631` | `1,1,1,1,1,1` |
| `DSC00485.JPG` | `Program AE` / `Auto` | `0.6 s` | `f/3.3` | `3200` | `0` | `6,744,028` | `5,999,328` | `744,700` | `2,1,2,2,2,1` |
| `DSC00486.JPG` | `Program AE` / `Manual` | `1.0 s` | `f/3.3` | `3200` | `+2` | `6,661,633` | `5,916,131` | `745,502` | `2,1,2,2,2,1` |

## 2. Structural & Encoder Findings (`CONFIRMED`)
- **Dual-JPEG MPF (`MPF0`) Container:** Every `.JPG` concatenates two complete `8-bit YCbCr 4:2:2` Baseline DCT (`SOF0`) JPEGs with **`0` trailing bytes** after the final `EOI`:
  - `MPImage1`: `4608×3456` (`SOI → APP1(Exif) → APP2(MPF) → DQT → SOF0 → DHT → SOS → EOI`).
  - `MPImage2`: `1440×1080` embedded playback preview (`SOI → APP1(Exif) → DQT → SOF0 → DHT → SOS → EOI`, `~527–749 KB`).
- **Dynamic Per-Shot Content-Adaptive JPEG Rate Control:** Despite constant tags `Sony:JPEGQuality = Standard` and `CompressedBitsPerPixel = 4`, **all 9 shots produced 9 distinct `DQT` quantization table pairs**:
  - Clean/low-entropy frames (`DSC00484`, `4.40 MB`) hit **`DQT = 1` across all 64 luma & chroma coefficients** (maximum possible 8-bit JPEG quantization fidelity).
  - High-noise `ISO 3200` long exposures (`DSC00485` `0.6 s`, `DSC00486` `1.0 s`) dynamically raise quantization steps up to `16` (luma) / `13` (chroma) so the compressed main image remains within the ~`6.0 MB` rate budget (`5.92–6.00 MB`).
  - **Architectural takeaway:** Standard stills already receive near-minimal quantization; modifying JPEG quality flags is unlikely to improve detail meaningfully compared to sensor noise reduction / demosaicing behavior.
- **Note on `ExposureMode = Manual` on `DSC00486`:** `ExifIFD:ExposureMode` switches to `Manual` whenever non-zero `ExposureCompensation` (`+2`) is applied in `Program AE`, rather than true manual aperture/shutter priority (`Sony:ExposureMode` remains `Program AE`).

## 3. Sony MakerNote Internals (`CONFIRMED` / `INFERRED`)
- **Metadata Signature:** `MetaVersion (0x0034) = "THm211000000000"`, `FaceInfoOffset = 94`, `FaceInfoLength = 9`, `CameraTemperature = 13 C`, `HighISONoiseReduction2 = Normal`, `HDR = Off; Uncorrected image`.
- **Sony MakerNote Encryption (`CONFIRMED`):** Blocks `0x9400..0x940e` are stored encrypted via Sony's mod-`249` cubic substitution cipher `cipher = (plain^3) % 249` for bytes `0..248` (`249..255` identity), verified byte-for-byte against `ExifTool 13.64`. Tag `0x3000` (`328 B`) is stored unencrypted starting `4d 4d 00 5e` (`"MM\x00\x5e"` + ASCII capture timestamp).
- **Variable Telemetry Blocks Observed Across Sweep:**
  - `0x9401` (`2,832 B`, `2,051` varying bytes), `0x9408` (`700 B`, `359` varying bytes), `0x9403` (`400 B`, `196` varying bytes), `0x940b` (`400 B`, `169` varying bytes), `0x9402` (`388 B`, `103` varying bytes), `0x9400` (`152 B`, `41` varying bytes), `0x9404` (`424 B`, `35` varying bytes).
  - `0x9406` (`16 B`), `0x9407` (`64 B`), `0x940c` (`64 B`), `0x940e` (`16 B`) are all `0xFF`; `0x9405` (`1,496 B`) is all `0xFF` except offset `608` (`0x7F`); `0x9409`, `0x940a`, `0x940d` are constant headers.
- **Decoded State Correlates:**
  - `0x9404[2..5]`: `01 01 04 02` in `iAuto` (`DSC00478–479`) vs. `00 00 00 01` in `Program AE` (`DSC00480–486`) (`CONFIRMED` correlation).
  - `0x9400[25,27,29,31]`: `0x85` at `ISO 80–400` vs. `0x0A` at `ISO 3200` (`DSC00484–486`) (`CONFIRMED` correlation).
  - **Long-Exposure Processing / Dark-Frame Engagement (`DSC00485` `0.6 s` & `DSC00486` `1.0 s`):** `0x9402[7..8]` switches `1d 0c → 3b 0b`, `0x9403[7]` switches `02 → 21`, `0x9408[85]` flips `00 → 01`, and `0x9408[88..]` transitions from `0xFF` padding to `357+` populated telemetry bytes (`CONFIRMED` threshold between `1/80 s` and `0.6 s`, `INFERRED` to correspond to Sony Long Exposure NR / slow-shutter pipeline state).
  - `0x9408[2..45]` (`d1 00 18 45 0a 50...`): Big-endian signed 16-bit vectors (`fe e0`, `fe a5`, `fe ca` = `-288`, `-347`, `-310`, etc.) constant across `478–486`, consistent with factory optical/SteadyShot/sensor alignment data (`SPECULATIVE` exact meaning without firmware).

## 4. Video Container Anatomy (`MAH00477.MP4` / `.THM`, `CONFIRMED`)
- **Box Layout:** `ftyp` (`MSNV`, `mp42`, `isom`) → `uuid PROF` (`0x1c`, `148 B`) → `mdat` (`20,694,474 B`) → `moov` (`6,185 B`).
- **Profile Metadata vs. Actual Bitstream:** `uuid PROF` embeds `FPRF`, `APRF` (`mp4a`, `48000 Hz`, `128 kbps` nominal), and `VPRF` (`avc1`, `0x014d4028` = H.264 `Main@L4.0`, `1280×720`, `9,000 kbps` Avg / `20,000 kbps` Max, `29.97 fps`). Actual `mdat` encodes at **`11.78 Mbps` VBR**, fixed **15-frame (`0.50 s`) IDR GOP** (`stss` indices `1, 16, 31, 46...`) with **`has_b_frames = 3`**, and `AAC-LC 48 kHz stereo 120.5 kbps`, accompanied by track-level `USMT`/`MTDT` UUID boxes and a `160×120` DCF `.THM` thumbnail.
