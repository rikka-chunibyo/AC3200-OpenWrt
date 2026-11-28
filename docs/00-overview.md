# TP-Link Archer C3200(CA) v1.0 overview

Bring-up recorded on 2026-11-27. The router label reads Archer C3200(CA), Ver: 1.0. AC3200 is the advertised Wi-Fi speed class. The goal is a native OpenWrt installation with its own kernel and userspace.

| Item | Finding |
| --- | --- |
| Platform | Broadcom Northstar ARMv7 at 1 GHz, with 128 MiB RAM reported by CFE |
| Storage | 16 MiB SPI flash address space, with 15.5625 MiB currently allocated to kernel and rootfs |
| Ethernet | Four gigabit LAN ports and one gigabit WAN, with physical switch port numbering still unverified |
| Wi-Fi | Three BCM43602 PCIe radios |
| Bootloader | CFE 7.14.43.25 with a working UART command prompt |
| Stock Linux | Vendor 2.6.36.4-based ARM kernel and a read-only SquashFS root |
| OpenWrt | No Archer C3200 profile in the checked 25.12.6 and snapshot `bcm53xx` catalogs |

The stock kernel booted successfully from RAM after an Ethernet TFTP transfer, using the installed rootfs. The most recent live test reached stock Linux userspace. A board-specific OpenWrt initramfs and a permanent installation remain untested. [RAM-boot results](18-ram-boot-tests.md)

The installed CFE, kernel payload, and SquashFS match the Canadian v1 factory archive labeled `Archer C3200(CA)_V1_160116`. [TP-Link Canada downloads](https://www.tp-link.com/ca/support/download/archer-c3200/v1/)

See the [research index](README.md) for the hardware, compatibility, recovery, and storage evidence.
