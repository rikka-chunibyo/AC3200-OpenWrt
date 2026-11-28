# Stock recovery and persistent OpenWrt

For the repeatable workflow, use the [installation guide](../INSTALL.md). This page records the hardware validation and stock restore rehearsal.

This procedure is for the TP-Link Archer C3200(CA) v1.0 with the observed 16 MiB SPI NOR. The original chip was read twice through CFE and independently checked off-device. The official Canadian 160116 payload matches the first 0xfc0000 bytes of those reads. The private full-chip backup supplies the complete original firmware region and the device-specific data. [TP-Link firmware](https://www.tp-link.com/ca/support/download/archer-c3200/v1/) / [Backup record](01-boot-and-flash.md#off-device-backups)

## Image and recovery layout

The [image preparation script](../src/openwrt/assemble.py) uses the public factory download and the compiled OpenWrt image inputs. It uses the pinned Archer build's standalone kernel and stripped target filesystem. The install payload is a raw firmware-region image for the RAM recovery tool.

| Range | Recovery and OpenWrt use |
| --- | --- |
| 0x000000 through 0x03ffff | Original CFE, read-only |
| 0x040000 through 0x43ffff | Kernel area with the original 512-byte prefix and an LZMA kernel at 0x040200 |
| 0x440000 through 0xfcffff | SquashFS and writable overlay |
| 0xfd0000 through 0xfeffff | Original reserved bytes, read-only |
| 0xff0000 through 0xffffff | Original NVRAM, read-only |

The OpenWrt kernel stream is 3,328,454 bytes. SquashFS occupies 4,977,660 bytes. The first erase-aligned block after SquashFS leaves 7,143,424 bytes for the overlay before filesystem overhead and settings. Initial LAN configuration follows the switch ports identified in the RAM test and the stock port assignments. The OpenWrt defaults disable the three AP sections. Radio power validation remains pending.

## Stock recovery

The recovery build is the tested OpenWrt initramfs with a recovery device tree. It runs entirely in RAM. Its sole writable MTD is the 0xf90000-byte firmware region labelled os-area. CFE, the reserved blocks, and NVRAM stay read-only. The restore payload is the exact same address range extracted from this unit's backup.

1. Connect the UART bridge and the direct Ethernet link. the test computer uses COM3 at 115200 and Ethernet 3 at 192.168.1.2/24.
2. Interrupt startup at the CFE prompt. Set CFE's temporary Ethernet address to 192.168.1.1/24. Serve rescue.bin via TFTP over the direct link.
3. In CFE use `boot -raw -tftp -addr=0x00008000 -max=0x00ef8000 192.168.1.2:rescue.bin`. Wait for the byte count, kernel entry and OpenWrt root prompt.
4. Check `/proc/mtd`, the observed offset of os-area, and its 64 KiB erase size. Verify that only os-area reports the MTD write bit. Bring up swp1 on the lab subnet and transfer the matching stock-os-area.bin to /tmp through authenticated SSH on that link.
5. Verify the restore payload's size of 16,318,464 bytes and its digest against that unit's private backup manifest. Write the verified file with `mtd write /tmp/stock-os-area.bin /dev/mtd1` once the live device name and geometry are confirmed.
6. Read back all four MTD regions in address order. The combined digest should match the private full-chip backup, assuming the reserved and board data still match the original. Boot the restored firmware normally.

The rescue TFTP load and execution were confirmed on hardware. The RAM device tree exposed the expected writable os-area at 0x040000 through 0xfcffff. The image and live stock region matched before programming. The SSH transfer used a temporary client key and a router host key pinned from UART, with the transfer endpoint limited to the direct lab link.

The stock restore rehearsal wrote the verified original bytes back through the RAM recovery image. The full 16 MiB readback matched the two original CFE reads. The lab went back to CFE after the rehearsal to test the OpenWrt kernel. The original stock firmware had booted before the rehearsal.

## OpenWrt installation

CFE's compressed TFTP loader decoded the exact packaged kernel into a 3,306,979-byte RAM buffer at 0x02000000. CFE stopped the TFTP session after decoding the stream, and reported the expected decoded length and entry address. A second CFE/TFTP boot brought up the RAM recovery system.

The complete OpenWrt region was transferred to the rescue system and matched the packaged payload's SHA-256. The live complete SPI image still matched the original backup. The installation used the same MTD region and writer as the stock rehearsal. A full-chip readback after programming and before first boot matched the expected concatenation of the original protected regions and the OpenWrt payload. Its

CFE then booted OpenWrt directly from flash. The console confirmed the native 6.12.112 kernel and a SquashFS root. OpenWrt mounted JFFS2 on /overlay and reported roughly 6.5 MiB available after setup. A marker written in the overlay survived a second normal boot and was removed. The on-device CFE, reserved, and NVRAM blocks matched the corresponding backup bytes after installation. Their combined

Wired LAN responded at 192.168.1.1 and served LuCI. WAN acquired a DHCP lease. The temporary the test computer TFTP rule and one-time rescue SSH key were removed at the end of installation.

On first boot, netifd reported all three radios up. The generated AP sections were disabled. The device settings were explicitly saved as disabled with country CA in the persistent overlay. After a normal reboot, netifd still reported the PHYs initialized and also reported them disabled. All three kernel interfaces reported type managed and flags 0x1002 with IFF_UP clear. This confirms the interfaces remain down at boot. Radio power and client tests remain pending. [Canadian Wi-Fi trial](21-openwrt-ram-stage1.md#canadian-wi-fi-trial)

A later read-only UART check verified the running kernel slot and SquashFS against the saved OpenWrt image, and verified CFE, the reserved region, and NVRAM against the original backup. The router was running the installed image with JFFS2 mounted, and LuCI responded over the direct Ethernet link.
