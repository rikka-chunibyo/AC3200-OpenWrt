# Firmware update and recovery paths

The only first-install path verified on the Archer C3200(CA) v1.0 is the CFE console with Ethernet TFTP and a RAM installer. The console requires UART. The survey below covers the Canadian stock 160116 firmware and this project's OpenWrt 25.12.6 build. [Installed firmware and recovery test](22-stock-recovery-and-install.md)

## Community first-install requirement

The community install needs to start from factory firmware on a closed Archer C3200(CA) v1.0 and complete over Ethernet or USB without UART. Verify the installer end to end on a stock unit, including boot into LuCI and preservation of board data. Before relying on an Ethernet recovery procedure, verify it with the matching genuine factory image on this revision. This requirement is still open.

The Canadian 160116 ZIP contains its own firmware upgrade PDF. It describes the ordinary authenticated stock web upgrade using the supplied BIN. Its restore section covers settings. The GPL archive's CFE directory contains Linux-side interface files, and the archive name survey found no Archer-specific rescue or TFTP guide. These sources leave a second, board-specific install or recovery entry point unconfirmed. [Canadian firmware bundle and GPL source](https://www.tp-link.com/ca/support/download/archer-c3200/v1/)

## First install from TP-Link firmware

| Path | Evidence for this hardware |
| --- | --- |
| Stock firmware upload over Ethernet | The v1 manual documents the authenticated firmware upgrade page and directs owners to select the matching TP-Link download. The Canadian download page mentions third-party firmware generally without identifying an Archer C3200 factory image or installation procedure. Static analysis of Canadian 160116 confirmed RSA verification before writing. The verifier requires a trusted signature. [Stock web verification](17-signature-verification.md#stock-web-firmware-upload) [v1 user guide, section 12.3](https://static.tp-link.com/resources/document/Archer_C3200_V1_UG.pdf) / [Canadian firmware downloads](https://www.tp-link.com/ca/support/download/archer-c3200/v1/) |
| TP-Link HTTP recovery | The vendor describes wired browser recovery on supported models. Its applicable-model list includes the Archer AX3200 and omits the Archer C3200. Availability, accepted image format, and verification behavior on the CA v1 remain unconfirmed. [TP-Link recovery FAQ](https://www.tp-link.com/us/support/faq/1482/) |
| Automatic or button-triggered TFTP | No model-specific procedure was found in the vendor documentation or observed in the recorded tests. The confirmed TFTP operation started from an explicit CFE console command. [CFE and boot record](01-boot-and-flash.md#uart-and-cfe) |
| USB recovery or installation | The manual documents the USB ports for network storage, media, and printer sharing. The firmware chapter uses a browser upload with USB storage removed. A USB first-install or recovery path remains unverified. [v1 user guide, chapters 7 and 12](https://static.tp-link.com/resources/document/Archer_C3200_V1_UG.pdf) |
| CFE console with Ethernet TFTP | Verified on this unit. CFE loaded and booted the locally built RAM image and later booted the installed kernel from SPI. UART selected and controlled the CFE loader. [Recovery and installation test](22-stock-recovery-and-install.md) |

The recorded raw CFE boot accepted the locally built image without a TP-Link signature. The stock Canadian 160116 web updater requires an RSA signature. The acceptance rules of a recovery uploader remain unverified. The CRC-32 evidence in the earlier notes establishes an integrity check in the updater examined there. [Boot image verification](17-signature-verification.md)

## Evidence from the exact firmware and published installers

The Canadian v1 quick-install guide describes the Reset button and the stock Factory Restore menu as settings resets. The Canadian recovery FAQ describes browser recovery for supported models and gives no C3200 procedure. A support reply to a C3200 v1 owner on firmware 170707 suggested trying generic recovery, and the thread records no successful recovery. The frequently surfaced TFTP example in the OpenWrt archive was for an Archer C2600. [Canadian quick-install guide](https://static.tp-link.com/res/down/doc/Archer_C3200%28CA%29_V1_QIG.pdf) / [Canadian recovery FAQ](https://www.tp-link.com/ca/support/faq/1482/) / [TP-Link support thread](https://community.tp-link.com/en/home/forum/topic/193284) / [Archived C2600 discussion](https://forum.archive.openwrt.org/viewtopic.php?id=54973)

An offline read of the saved CFE 7.14.43.25 image found the TFTP load and save help text already supported by the earlier boot tests. It also found the TP-Link Data Recovery text for showing and clearing backup data. A targeted string check found no HTTP server, recovery-page, or USB mass-storage boot markers. This check cannot rule out an unlabelled bootloader mode. The factory Linux root filesystem contains a TFTP client, which establishes availability after stock Linux starts. Automatic TFTP at boot remains unobserved. [Bootloader and backup evidence](01-boot-and-flash.md)

The public OpenWrt 25.12.6 and snapshot `bcm53xx/generic` catalogs list the ASUS RT-AC3200 and have no TP-Link C3200 entry. The pinned upstream build recipes cover the Archer C5 v2 and C9 v1, and the bundled TP-Link image tool has no C3200 identifier. FreshTomato's hardware compatibility list likewise identifies the ASUS model and has no Archer C3200 entry. No published, model-specific factory installer was found. [OpenWrt release profiles](https://downloads.openwrt.org/releases/25.12.6/targets/bcm53xx/generic/profiles.json) / [Snapshot profiles](https://downloads.openwrt.org/snapshots/targets/bcm53xx/generic/profiles.json) / [FreshTomato supported hardware](https://wiki.freshtomato.org/doku.php/hardware_compatibility)

The authenticated stock web page is the documented UART-free upload interface for this board. It is documented for the matching TP-Link firmware. The audited stock web updater requires a signature trusted by the compiled-in public key. The project's OpenWrt images do not have a TP-Link signature. [Stock web verification](17-signature-verification.md#stock-web-firmware-upload) The missing evidence for release is a successful first install on stock CA v1 over a documented upload or recovery path. The offline checks used the saved artifacts and did not run a new recovery or upload attempt on the installed router.

## Updates after OpenWrt is installed

LuCI's firmware upload uses OpenWrt sysupgrade and can provide the browser-based upgrade experience for a board-supported owner build. The Archer profile currently produces an initramfs. The separately packaged `openwrt-os-area.bin` is a raw firmware-region payload for the RAM installer. The generic `bcm53xx` upgrade script has no Archer C3200 handler for its split SPI layout. The host TRX checker also rejected the raw payload as a TRX image. [OpenWrt upgrade guide](https://openwrt.org/docs/guide-user/installation/generic.sysupgrade) / [Local image recipes](../src/openwrt/patches/0001-archer-c3200-ca-v1.patch) / [Local upgrade hooks](https://github.com/openwrt/openwrt/blob/v25.12.6/target/linux/bcm53xx/base-files/lib/upgrade/platform.sh)

Browser upgrades need a board-specific sysupgrade image and handler that validate the device and layout, write only the firmware region, and are tested for configuration retention, boot, and recovery. This would give users wired updates after the first install. The stock-to-OpenWrt installation question remains open.

OpenWrt's built-in failsafe runs from the installed kernel and root filesystem. The local build includes its preinit hooks, but the Archer device tree has no board-specific button mapping and wired failsafe entry has not been verified. It would be useful for recovering settings on a bootable installation. The tested CFE RAM recovery remains the path for restoring the firmware itself.

### Add GRETAP over SSH

The build configuration selects the GRE protocol scripts and LuCI GRE editor. On the existing Archer 25.12.6 installation, signed APKs built against that installation's exact kernel ABI added GRETAP to the writable overlay. The packages used about 160 KiB and a brief network service restart registered the new protocols.

For an existing installation, use a package bundle for that image's kernel ABI and signing key. Check the installed kernel package with `apk list --installed kernel`. Its full version includes the ABI hash. Matching just the OpenWrt release and the version from `uname -r` does not establish compatibility.

With the compatible APKs and their checksum manifest copied to `/tmp/gretap-packages`, run these checks over SSH.

```sh
cd /tmp/gretap-packages &&
sha256sum -c SHA256SUMS &&
apk --no-network verify ./*.apk &&
apk --no-network add --simulate ./*.apk
```

When the checks pass and the simulation lists only the GRE packages and their dependencies, install them from that directory with `apk --no-network add ./*.apk`. Load the modules with `kmodloader`, then run `/etc/init.d/network restart` from a wired LAN connection. Reconnect over SSH and check `ubus call network get_proto_handlers` for `gretap` and `grev6tap`. In LuCI, open **Network**, select **Interfaces**, then choose **Add new interface**.
