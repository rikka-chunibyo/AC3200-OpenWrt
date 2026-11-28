# AC3200-OpenWrt

Native OpenWrt for the **TP-Link Archer C3200(CA) Ver: 1.0**. The tested port runs OpenWrt 25.12.6 and Linux 6.12.112 from the router's 16 MiB SPI flash.

Start with the [installation guide](INSTALL.md) and the [install files](install/). One Windows or Linux computer can run the full install. UART carries bootloader commands and console output. Ethernet carries the rescue and install images.

| Area | Verified on the Canadian v1.0 board |
| --- | --- |
| Firmware | Internal flash boot, SquashFS root, and persistent JFFS2 overlay |
| Ethernet | Wired LuCI at 192.168.1.1 and a WAN DHCP lease |
| Wi-Fi | Three BCM43602 radios enumerate. Client and transmit-power validation remain open. |
| Recovery | UART and Ethernet RAM rescue with a stock rewrite verified by full-chip readback |
| Storage | About 6.5 MiB free on the writable overlay after initial setup |

The [research index](docs/README.md) covers the board, tests, and recovery evidence. The [build guide](src/openwrt/README.md) includes the pinned OpenWrt source, board patch, config, and image assembly recipe. Owners create their own private stock backup during installation.

This is an experimental port verified on the Canadian v1.0 board with factory firmware 160116. Source files and patches retain their license and attribution notices. [Sources and licenses](src/openwrt/README.md#sources-and-licenses)
