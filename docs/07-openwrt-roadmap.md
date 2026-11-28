# Native OpenWrt assessment and roadmap

The OpenWrt 25.12.6 release and current snapshot `bcm53xx/generic` profiles were checked on 2026-11-27. They contain no Archer C3200 target. Native OpenWrt looks viable because the existing target builds the relevant Ethernet and switch drivers, and it packages a host driver and firmware for the radios. Acceptance on the Archer still requires a board-specific device tree and image. [Release profiles](https://downloads.openwrt.org/releases/25.12.6/targets/bcm53xx/generic/profiles.json) · [Snapshot profiles](https://downloads.openwrt.org/snapshots/targets/bcm53xx/generic/profiles.json)

The persistent image should provide normal router operation from internal flash, with LuCI, routing, firewall, DHCP and DNS, and the validated radios. The measured Archer kernel and root filesystem both fit the proposed storage budget. Reserve USB extroot for larger optional packages and data. [Measured flash budget](31-storage-reclamation.md#capacity-for-a-self-contained-openwrt-image)

## Reference boards

| OpenWrt target | What it contributes | Image or board difference |
| --- | --- | --- |
| ASUS RT-AC3200 | Closest starting point for the Northstar SoC, BCM43602 radios, integrated switch, and USB | 256 MiB RAM in its device tree, 128 MiB NAND, and ASUS TRX with UBI |
| Netgear R8000 | Second BCM4709 and BCM43602 board reference | Netgear CHK image and its own board layout |
| D-Link DIR-890L | Another `bcm53xx` profile with the BCM43602 AP firmware | D-Link SEAMA packaging and a second-stage loader |

The ASUS image was downloaded for inspection and its SHA-256 matched the release catalog. Its OpenWrt 25.12.6 compressed kernel stream is 3,196,879 bytes (3.05 MiB). The Archer's current kernel partition is 1,507,328 bytes (1.44 MiB). The ASUS, Netgear, and D-Link artifacts are reference inputs for a port. Flashing any of those images onto the Archer would use another product's device tree and storage layout. [ASUS device tree](https://raw.githubusercontent.com/torvalds/linux/master/arch/arm/boot/dts/broadcom/bcm4709-asus-rt-ac3200.dts) · [Netgear device tree](https://raw.githubusercontent.com/torvalds/linux/master/arch/arm/boot/dts/broadcom/bcm4709-netgear-r8000.dts) · [OpenWrt image recipes](https://raw.githubusercontent.com/openwrt/openwrt/main/target/linux/bcm53xx/image/Makefile)

## Bring-up sequence

1. The Archer-specific `bcm53xx` initramfs boots through CFE/TFTP with a working UART and all five SPI partitions read-only. The full chip matched the backup after testing.
2. Wired LuCI and WAN DHCP work in RAM. Verify the other LAN jacks, VLAN isolation, and routing.
3. All three Wi-Fi radios reached AP state in RAM. They remain disabled while firmware regulatory and power handling are checked. Verify client connectivity, USB, and optional extroot.
4. The stock restore rehearsal and persistent install succeeded. CFE boots the Archer image from SPI and the JFFS2 overlay persists across reboots. [Recovery and installation](22-stock-recovery-and-install.md)

The Linux and OpenWrt sources provide a route to a native kernel here. The vendor-kernel and OpenWrt-userspace approach used on the HH4000 remains a fallback if a device-specific dependency blocks the native route. [Hardware and drivers](10-hardware-and-upstream.md) · [Native RAM boot](21-openwrt-ram-stage1.md) · [Flash budget](31-storage-reclamation.md)
