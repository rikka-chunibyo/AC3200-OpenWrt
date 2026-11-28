# Native OpenWrt RAM build

## Source and build environment

The first Archer-specific build is based on OpenWrt `v25.12.6`, commit `64900e756efa667774214f9c6b17c113222e01f7`, with sources pinned in the [build guide](../src/openwrt/README.md). Its Linux target is `bcm53xx/generic` with kernel 6.12. The toolchain is the official ARM Cortex-A9 GCC 14.3.0 musl bundle from the same release. Its SHA-256 is `f82ef948f8d15a54ca113077972e73b35d4acf1025a42019ff1f11cce5cc0d0c`. The release-pinned package and LuCI feeds supply the base web UI. [OpenWrt source tag](https://github.com/openwrt/openwrt/tree/v25.12.6) · [Release checksums](https://downloads.openwrt.org/releases/25.12.6/targets/bcm53xx/generic/sha256sums)

The [board patch](../src/openwrt/patches/0001-archer-c3200-ca-v1.patch) contains the DTS and RAM image profile. It declares 128 MiB RAM, the UART, candidate Northstar switch and USB nodes, and the measured SPI map. Every SPI region is marked read-only. Switch ports have temporary physical-index labels until their jacks are mapped. The image recipe produces an initramfs zImage with an appended device tree. The profile has no persistent image targets.

The [config fragment](../src/openwrt/archer-c3200.config) selects the packages and build profile.

## Recovery evidence and current stage

The exact Canadian factory archive is the official 160116 download. The downloaded BIN matches the installed CFE partition and the complete stock SquashFS. The installed kernel payload matches as well. The comparison identified a 512-byte prefix at the start of the stock kernel partition that the CFE `flash0.kernel` view skips. See the [corrected backup record](01-boot-and-flash.md#off-device-backups). [TP-Link Canadian firmware](https://www.tp-link.com/ca/support/download/archer-c3200/v1/)

Two independent CFE reads of the complete 16 MiB chip matched. The verified private copy was retained off-device. The official factory payload matches the first 0xfc0000 bytes of the raw chip. The remaining device-specific bytes are covered by the private SPI backup. The later [stock restore rehearsal](22-stock-recovery-and-install.md#stock-recovery) verified the complete chip readback after rewriting the firmware region.

The first build stopped at the host util-linux dependency. Its Meson build needs the workspace-local ncurses pkg-config files plus explicit host include and library flags for terminfo. Rebuilding that host utility succeeded and the native OpenWrt build resumed. See the linker retry and resumed build logs under work.

the test computer now keeps the home Internet route through its normal Ethernet and Wi-Fi. The Realtek USB adapter named Ethernet 3 has static 192.168.1.2/24 and no default gateway. The Archer answers ARP on that cable with CFE's temporary address 192.168.1.1/24. The first TFTP attempt timed out because the existing TFTP rules covered the original Ethernet adapter. After the user approved a temporary Windows Firewall rule for Python UDP 69 on Ethernet 3 between these two addresses, a 2,049-byte CFE TFTP load completed. Windows still selected the home gateway for Internet traffic. A temporary rule with a 30-minute expiry allowed both the probe and the RAM image transfers. The Windows helper recorded removal of the rule after testing.

## Native RAM boot and SPI protection

CFE loaded the Archer zImage with its appended device tree over Ethernet TFTP and booted OpenWrt 25.12.6 with Linux 6.12.112. UART confirmed kernel startup and provided the live console.

The first build marked the stock partitions read-only. OpenWrt's MTD splitter nevertheless created a writable child because the factory filesystem partition was named `rootfs`. A full-chip read from the first RAM boot matched the backup. The device-tree source now labels that partition `stock-rootfs`. The corrected test artifact contains the same zImage with a revised appended DTB. The original generated initramfs file is superseded.

The corrected read-only RAM test image is 7,794,995 bytes. Its SHA-256 is `3738f304095a8ceb9ac8b223f5b253b9afe5dcc94f840b3e4d457cf14243594a`. The corrected build booted through CFE/TFTP. Its root filesystem was tmpfs, all five MTD devices had flags `0x800` with the write bit clear, and the flash erase size was 65,536 bytes. The full 16 MiB chip still matched the two CFE backups after the tests. The RAM trial issued no flash writes. The later [stock restore and installation](22-stock-recovery-and-install.md) used a separate recovery image.

## Wired networking

The native B53 driver detected a BCM53012 revision 5 switch. Repeated packet-count tests identified the connected lab jack as `swp1`. The RAM configuration assigned it `192.168.1.3/24` with DHCP disabled on this link. Ping and LuCI's login endpoint responded from the test computer. The RAM configuration used `swp0` for WAN and received an upstream DHCP lease. The remaining physical jacks, VLAN isolation, and forwarding between LAN and WAN still need testing.

## Canadian Wi-Fi trial

The user confirmed the router is physically operating in Canada. The test used `CA` in the wireless configuration and as the kernel regulatory hint. The kernel showed a global Canadian domain and a driver-managed `99` domain per radio. Native brcmfmac and the BCM43602 AP firmware exposed all three PHYs. The advertised channel flags allowed the selected 20 MHz AP channels for the trial. [ISED RSS-247](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/devices-and-equipment/radio-equipment-standards/radio-standards-specifications-rss/rss-247-digital-transmission-systems-dtss-frequency-hopping-systems-fhss-and-licence-exempt-local)

| Radio in this boot | Band | Test channel |
| --- | --- | ---: |
| radio1 | 2.4 GHz | 1 |
| radio0 | 5 GHz | 36 |
| radio2 | 5 GHz | 149 |

Each radio reached AP state with a temporary WPA2 configuration. All three reported 31 dBm through `iw` after OpenWrt requested 5 dBm. The brcmfmac driver reads the firmware's `qtxpower` value and divides it by four, and its automatic power value is 127. The readback is consistent with that automatic value and gives no calibrated RF measurement. Testing stopped before any client association or throughput tests. Temporary AP settings were cleared in RAM, and all three radios were confirmed down through OpenWrt status and the interface flags.

The installed OpenWrt wireless script calls the PHY power setter during setup and proceeds regardless of its exit status. The brcmfmac setter returns EIO if its primary interface is down. A setup-time rejection could explain the automatic readback, but the available RAM boot log did not establish that this happened. A follow-up needs to capture the individual setter result and independently verify the board's effective RF limits before resuming AP testing.

The [persistent installation](22-stock-recovery-and-install.md) later verified the flash layout and restore path. Firmware country and power handling, remaining LAN/WAN tests, and USB validation remain open. See the [measured standalone capacity](31-storage-reclamation.md#capacity-for-a-self-contained-openwrt-image).
