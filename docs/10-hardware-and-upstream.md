# Hardware and upstream support

| Subsystem | Evidence on this Archer C3200(CA) v1.0 | OpenWrt implications |
| --- | --- | --- |
| CPU | CFE reported 1 GHz. The vendor Ethernet module identifies an ARMv7 build. A published teardown identifies a BCM4709A-series SoC, consistent with the BCM4709A0 Northstar reference boards. The exact chip marking on this unit was not read directly. | Start with OpenWrt `bcm53xx/generic` and the BCM4709 device tree family. |
| RAM | CFE reported 131,072 KiB and an 800 MHz DDR clock. | Describe 128 MiB of measured memory for the port. |
| Flash | The stock kernel reported `bcmsflash` and a map ending at `0x1000000`. The native RAM boot confirmed 64 KiB erase blocks and a complete matching 16 MiB read. | Use the Northstar SPI flash path and preserve the original boot, reserved, and NVRAM ranges. |
| CFE and UART | CFE 7.14.43.25 and a working `ttyS0` console at 115200 8N1. | Serial is available for RAM boot diagnostics. |
| Ethernet | TP-Link specifies four gigabit LAN ports and one gigabit WAN. The stock rootfs ships `et.ko` and its symbols include RoboSwitch setup. OpenWrt detected a BCM53012 revision 5 switch. Packet counts identified the connected LAN jack as switch port 1, and port 0 acquired a WAN lease. | The upstream `bgmac` and `b53` drivers provide working wired management. Map the remaining jacks and test isolation and routing. |
| Wi-Fi and PCIe | Stock Linux enumerated three `14e4:aa52` devices and initialized three BCM43602 radios with `bcmdhd`. Native OpenWrt enumerated the PLX PEX8603 switch and three BCM43602 PHYs. | Native `brcmfmac` and packaged AP firmware brought up all three AP interfaces. Verify regulatory and power handling, client association, and throughput. [Wi-Fi trial](21-openwrt-ram-stage1.md#canadian-wi-fi-trial) |
| USB | The stock boot registered xHCI, EHCI, OHCI, and USB Mass Storage. TP-Link specifies one USB 2.0 and one USB 3.0 port. | Validate both ports and their power controls on the board-specific OpenWrt kernel. USB can provide extroot once it works during early boot. |
| Buttons and LEDs | The model has reset, WPS, Wi-Fi and LED controls. GPIO assignments on this board remain unverified. | Map them after serial and Ethernet work. |

The stock module's version magic is `2.6.36.4brcmarm SMP preempt mod_unload ARMv7`. Its root filesystem includes the vendor Ethernet, Wi-Fi, and acceleration modules. A native port uses the upstream kernel drivers and compatible radio firmware. Stock hardware acceleration and Wi-Fi performance remain targets for measurement. [Board teardown](https://www.smallnetbuilder.com/wireless/wireless-reviews/tp-link-archer-c3200-ac3200-wireless-tri-band-router-reviewed/) · [TP-Link model specifications](https://www.tp-link.com/ca/home-networking/wifi-router/archer-c3200/)

Upstream Northstar device trees define the SPI controller, UART, PCIe, USB, Ethernet MACs, and integrated switch interfaces. The OpenWrt `bcm53xx` configuration enables the platform and Ethernet drivers. [Northstar SPI device tree](https://raw.githubusercontent.com/torvalds/linux/master/arch/arm/boot/dts/broadcom/bcm5301x.dtsi) · [Northstar platform device tree](https://raw.githubusercontent.com/torvalds/linux/master/arch/arm/boot/dts/broadcom/bcm-ns.dtsi) · [OpenWrt kernel configuration](https://raw.githubusercontent.com/openwrt/openwrt/openwrt-25.12/target/linux/bcm53xx/config-6.12)

The `brcmfmac` PCI table includes the BCM43602 raw ID `0xaa52`. OpenWrt's `brcmfmac-firmware-43602a1-pcie` package supplies a Broadcom binary AP firmware for it. [Raw ID identification](https://lkml.iu.edu/2301.3/09141.html) · [Linux driver](https://raw.githubusercontent.com/torvalds/linux/master/drivers/net/wireless/broadcom/brcm80211/brcmfmac/pcie.c) · [OpenWrt firmware package](https://raw.githubusercontent.com/openwrt/openwrt/main/package/firmware/linux-firmware/broadcom.mk)

## How the interfaces appear in LuCI

Network > Devices shows five front-panel Ethernet switch ports. `swp0` is assigned to WAN and `swp1` through `swp4` are assigned to the `br-lan` bridge. The lab cable was mapped to `swp1`. The physical order of the other LAN jacks still needs a cable test. Linux also lists the CPU-facing Ethernet interfaces and virtual bridge in this view. [Archer image preparation](../src/openwrt/assemble.py) / [Wired RAM test](21-openwrt-ram-stage1.md#wired-networking)

The six external Wi-Fi antennas are physical components. OpenWrt enumerates the three BCM43602 radios under Network > Wireless, with one 2.4 GHz radio and two 5 GHz radios. The antenna-to-radio wiring has not been traced on this unit. [TP-Link v1 datasheet](https://static.tp-link.com/resources/document/Archer_C3200_V1_Datasheet.pdf)
