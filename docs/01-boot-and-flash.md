# Bootloader, flash map, and backups

## UART and CFE

The Mega 2560 USB-to-UART bridge enumerated on the test computer as COM3. The target and USB serial links used 115200 8N1. The [bridge client](../Arduino/hh4000_bridge.py) was fetched from the project files. UART capture and CFE input ran on the test computer, where the Mega was connected.

A normal power-on printed the CFE 7.14.43.25 banner, booted Linux, and mounted SquashFS. Enter at the Linux console activation prompt returned `Archer C3200 login:`. At the next power-on, one Ctrl+C during the CFE banner stopped startup at `CFE>`. The `help` command echoed and returned to the prompt. Broadcom documents Ctrl+C as a CFE startup interrupt. [Broadcom CFE functional specification](https://xinu.cs.mu.edu/images/3/39/Cfe-broadcom.pdf)

CFE help described its TP-Link Data Recovery commands as viewing and clearing backup data. An HTTP firmware recovery page for the CA v1 board remains unverified. TP-Link publishes a general recovery procedure and notes that support varies by model. [TP-Link recovery guide](https://www.tp-link.com/us/support/faq/1482/)

## Stock flash map

The stock kernel reported four MTD partitions on `bcmsflash`. End offsets are exclusive.

| Region | Start | End | Size |
| --- | ---: | ---: | ---: |
| `boot` | `0x000000` | `0x040000` | 256 KiB |
| `linux` | `0x040000` | `0x1b0000` | 1,472 KiB |
| `rootfs` | `0x1b0000` | `0xfd0000` | 14,464 KiB |
| Unlabelled in the stock log | `0xfd0000` | `0xff0000` | 128 KiB |
| `nvram` | `0xff0000` | `0x1000000` | 64 KiB |

The ordinary CFE boot used `flash0.kernel`. Read-only loads also confirmed `flash0.boot` and `flash0.rootfs`. The unlabelled region's purpose and any additional storage outside this map remain unverified. See [flash capacity](31-storage-reclamation.md) for the resulting budget.

## Off-device backups

The backup used CFE to read named flash regions into RAM. Ethernet TFTP transferred the backups to the test computer. UART carried CFE commands and console output. The temporary CFE Ethernet address was used on the direct cable, then restored to `192.168.0.1` at the end of each backup run. These reads did not program flash.

| Backup | Bytes | Verification |
| --- | ---: | --- |
| `boot.raw.bin` | 262,144 | Two independent CFE reads matched |
| `cfe.decompressed.bin` | 268,660 | Decoded LZMA stream contains the running CFE version |
| `kernel.raw.bin` | 1,507,328 | CFE kernel view begins 512 bytes into the Linux partition and overlaps the first 512 bytes of rootfs |
| `kernel.decompressed.bin` | 3,650,304 | CFE exported the stock kernel load buffer |
| `rootfs.raw.bin` | 14,811,136 | Full partition, with a readable SquashFS 4.0 superblock and directory tree |
| `spi-full.raw.bin` | 16,777,216 | Two full-chip CFE reads matched each other and the earlier partition backups |

All six checksums were verified off-device. The raw backups and local captures are private. The two independent full-chip reads include the kernel prefix, the unlabelled region, and device-specific NVRAM. The official Canadian 160116 BIN matches the first 0xfc0000 bytes of the installed SPI image, after its 512-byte file wrapper. The stock firmware-region restore was tested with a full-chip matching readback. See the [recovery procedure](22-stock-recovery-and-install.md#stock-recovery). The device-specific regions were preserved throughout.
