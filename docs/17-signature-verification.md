# Boot image verification

The 256 KiB SPI `boot` partition was read twice. The matching backup contains an LZMA stream that decodes to a 268,660-byte CFE image with the running version string `7.14.43.25`. The boot log identifies CFE as the named flash bootloader and shows two earlier decompression messages. The available evidence does not identify an additional loader or establish policy for the SoC's Boot ROM. [Boot backup and flash map](01-boot-and-flash.md)

The CFE disassembly showed that the command described as verifying and booting an OS delegates to the raw loader for the stock kernel. The traced raw path loads the data, optionally decompresses it, sets up the handoff, and transfers execution to the kernel. No public-key signature check was identified in that path.

The CRC-32 routine located in the same image belongs to the firmware flash updater. Its presence establishes an integrity check in that updater. Earlier boot stages and any additional checks in the vendor upgrade process remain unverified.

The hardware test used the exact stock kernel. Its success confirms a working CFE network boot path for those bytes. CFE later booted the board-specific OpenWrt kernel from both RAM and the normal SPI kernel location. [Stock RAM boot](18-ram-boot-tests.md) [OpenWrt installation](22-stock-recovery-and-install.md)

## Stock web firmware upload

The stock Canadian 160116 web uploader **requires an RSA signature**. This result comes from static inspection of the checksum-verified factory SquashFS dumped from the Archer C3200(CA) v1.0. The archived TP-Link BIN separately matched its recorded SHA-256. [Factory backup record](01-boot-and-flash.md#off-device-backups) / [Canadian firmware download](https://www.tp-link.com/ca/support/download/archer-c3200/v1/)

The normal upload handler in `usr/bin/httpd` calls `rdp_verifyFirmware` before it calls the firmware writer. A verification failure goes to the upload error path. The validator in `lib/libcmm.so` checks the size, MD5 digest, RSA signature, product identity, and hardware-version compatibility. The verified success path requires both the integrity check and a successful RSA result. The RSA verifier receives a public-key constant embedded in the installed library.

A factory web install on this build therefore requires an image signed by a key trusted by that verifier. The project OpenWrt images were built without a TP-Link signature. The findings cover the standard stock HTTP upload on the audited firmware. The model-specific Ethernet recovery mode and its image acceptance remain unverified.
