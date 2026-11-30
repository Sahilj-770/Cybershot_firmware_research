# Risk Register — Sony Cyber-shot DSC-W730

No operation classified `Moderate`, `High`, or `Destructive` may be executed without explicit user confirmation, full baseline backup, and a verified recovery method.

| Risk ID | Operation / Failure Mode | Severity | Likelihood | Mitigation / Hard Gate |
|---|---|---|---|---|
| **RSK-01** | **Permanent bricking from unbacked NAND/NVRAM writes** | **Destructive** | High (if writes attempted) | Sony published **no official recovery firmware** for `DSC-W730`. **Hard gate:** Never write flash, bootloader, or NVRAM without a complete, verified dump and proven recovery path. |
| **RSK-02** | **Loss of factory sensor/lens/AF/WB calibration** | **Destructive** | High (on blind EEPROM/service writes) | CCD defect maps, OIS gyro offsets (`SE403`/`IC402`), and flange/AF tables live in factory NVRAM/EEPROM. **Hard gate:** Never invoke undocumented `Adjust`/calibration write commands. |
| **RSK-03** | **Sending unknown USB vendor commands (`0x054C`)** | **High** | Moderate | Unknown SCSI/PTP/vendor opcodes can trigger destructive diagnostic resets, mode locks, or NVRAM corruption (`Sony-PMCA-RE` `senser` attempts on `DSC-W830` already fail/timeout). **Hard gate:** Strictly read-only standard descriptors and documented PTP `Get*` opcodes only. |
| **RSK-04** | **Using `Zadig` to replace Windows USB Mass Storage/MTP drivers** | **Low–Moderate** | Moderate | Overwriting native drivers breaks normal Windows file access until manually uninstalled in Device Manager. **Mitigation:** Use passive `USBPcap` + `UsbTreeView` first; avoid `Zadig` in Stages 2–4. |
| **RSK-05** | **Flash capacitor high-voltage shock & PCB short during teardown** | **High** | High (if disassembled carelessly) | `DSC-W730` includes a Xenon flash tube & high-voltage charge capacitor (`RL-1003`/flash circuit). **Hard gate:** No teardown until justified; discharge flash cap safely per L2/L3 safety instructions. |
| **RSK-06** | **Logic-level / short-circuit damage on unidentified PCB pads** | **High–Destructive** | High (on blind probing) | Connecting 3.3V/5V USB-UART TX or shorting pads on `SY-1005` (`1.8V` DDR/core rails) can fry `MB91696A` I/O. **Hard gate:** Require Level 3 schematics (pages 7–26), verified GND, and voltage measurement before touching any pad. |
| **RSK-07** | **Corrupting original evidence (`evidence/`)** | **Low** | Low | Copy files to `analysis/` before hex editing, parsing, or transcoding; record SHA-256 checksums in `evidence_inventory.md`. |
| **RSK-08** | **Wrong-camera tool contamination (`PMCA-RE` / `CHDK` / `fwtool`)** | **Moderate** | Low | `DSC-W730` is `MB91696A`, not `CXD41xx`/`CXD900xx` or Canon DIGIC. Do not run `pmca-console` update/service write workflows against `DSC-W730`. |
