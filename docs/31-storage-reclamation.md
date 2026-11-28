# Flash capacity and storage options

## Current budget

The observed SPI flash map spans **16 MiB**. The contiguous kernel and rootfs regions occupy **15.5625 MiB**. The remainder is 256 KiB of boot data, 64 KiB of NVRAM, and a 128 KiB unlabelled gap. The gap's purpose remains unverified, so the capacity estimates exclude it. [Stock flash map](01-boot-and-flash.md#stock-flash-map)

| Item | Size |
| --- | ---: |
| Current kernel partition | 1.4375 MiB |
| Current rootfs partition | 14.125 MiB |
| Combined kernel and rootfs area | 15.5625 MiB |
| Illustrative kernel allocation for a port | 4 MiB |
| Space left for rootfs and overlay in that example | 11.5625 MiB, before alignment and filesystem overhead |

A repartition can trade space between the kernel and filesystem. That could solve kernel fit, since the measured ASUS reference kernel is 3.05 MiB. It cannot increase the capacity of the chip. For a 4 MiB kernel area starting at 0x040000, the proposed rootfs and overlay area would span 0x440000 through 0xfcffff. Both boundaries align with the measured 64 KiB erase blocks. Verify the CFE image header, kernel offset, and upgrade and recovery behavior before using this split. [OpenWrt image comparison](07-openwrt-roadmap.md#reference-boards)

CFE, the Linux flash map, and any installer or recovery image all need to agree on where the kernel and filesystem live. Changing Linux's partition table alone gives Linux a different view of the same bytes. The CFE backup and stock recovery path must be verified before changing the layout.

The exact-model TP-Link GPL source in the published C3200 v1 source archive defines the observed SPI offsets in Linux's arch/arm/mach-brcm-hnd/board_ns.c. This confirms the vendor Linux map is fixed in its kernel. Separately, a read-only CFE load from flash0.kernel returned the full 4 MiB requested into RAM. That shows the CFE read device spans beyond the stock Linux kernel partition. A larger kernel flashed at its normal entry offset and the revised rootfs layout still need end-to-end validation. [TP-Link GPL source listing](https://www.tp-link.com/ca/support/download/archer-c3200/v1/)

## Capacity for a self-contained OpenWrt image

The official ASUS RT-AC3200 OpenWrt 25.12.6 image is a measured reference. Its SHA-256 matched the release catalog, and its extracted SquashFS occupied **4,573,326 bytes (4.36 MiB)**. The filesystem contained LuCI, `netifd`, `dnsmasq`, `firewall4`, an AP daemon, the `brcmfmac` module, and BCM43602 radio firmware. [OpenWrt release profiles](https://downloads.openwrt.org/releases/25.12.6/targets/bcm53xx/generic/profiles.json)

The Archer build's standalone kernel measured **3,328,435 bytes (3.174 MiB)** after LZMA compression and appending the device tree. It fits a 4 MiB kernel slot even after allowing 512 bytes for a stock-style prefix. The XZ SquashFS built from the Archer's staging tree measured **4,977,596 bytes (4.747 MiB)** and includes LuCI, network services, and the BCM43602 firmware. That leaves **7,146,564 bytes (6.815 MiB)** in the proposed 11.5625 MiB filesystem area before erase alignment, writable filesystem reserves, and settings.

The installed build booted from SPI with about 6.5 MiB free on its JFFS2 overlay after first setup. [Final layout and installation](22-stock-recovery-and-install.md) The measured footprint supports a self-contained router install with USB extroot available for larger optional packages and data. [Native RAM tests](21-openwrt-ram-stage1.md)

## Adding usable package and settings space

A small internal OpenWrt install can use **USB extroot** for a larger writable overlay. The onboard flash still needs to fit the bootable image and the early-boot USB, storage, and filesystem support that mounts extroot. The Archer's USB controller initialized under stock Linux. Early-boot USB and extroot on a C3200 OpenWrt image remain untested. [OpenWrt extroot documentation](https://openwrt.org/docs/guide-user/additional-software/extroot_configuration)

A persistent layout needs to preserve the bootloader and board data and keep a verified local recovery path. A larger internal flash chip would be a hardware change and depends on support from the board, SPI controller, CFE, and recovery tooling.
