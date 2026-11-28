# Stock kernel RAM-boot test

## Test setup

The verified 3,650,304-byte decompressed stock kernel was served from the test computer over the direct Ethernet cable. Its checksum was matched to the off-device backup before transfer. The Arduino on COM3 carried CFE commands and the serial capture at 115200 8N1. The boot command used CFE's documented TFTP loader and the RAM entry address observed in the stock boot. · [Broadcom CFE boot command documentation](https://xinu.cs.mu.edu/images/3/39/Cfe-broadcom.pdf)

## Confirmed result

1. CFE requested the verified image by TFTP and acknowledged all 3,650,304 bytes.
2. UART showed the raw TFTP loader, the same byte count, and CFE starting the kernel.
3. Linux mounted the installed on-flash SquashFS and reached the userspace UART activation prompt.

This verified a **kernel boot from RAM**. Root was the existing stock SquashFS on SPI flash. The test left the router running stock Linux and issued no persistent firmware writes. The subsequent [OpenWrt RAM test](21-openwrt-ram-stage1.md) used a fully RAM-resident initramfs.
