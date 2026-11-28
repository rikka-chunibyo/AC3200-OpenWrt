# Archer C3200 installation notes

Follow the [installation guide](INSTALL.md) for the TP-Link Archer C3200(CA) Ver: 1.0. Check the physical label, board wiring, serial port, and direct Ethernet subnet before opening the console.

1. Verify the supplied images using the checksum manifest.
2. Use UART at 115200 8N1 to interrupt CFE and boot RAM rescue over Ethernet TFTP.
3. Check that rescue Linux is running from RAM and that its sole writable MTD is the firmware region.
4. Verify two independent off-device stock reads before programming. Confirm the full flash readback before rebooting.
5. Confirm normal flash boot and wired LuCI. Keep original flash, stock payloads, keys, and serial captures private.

An [Arduino Mega bridge](Arduino/hh4000_bridge/hh4000_bridge.ino) is included. Use the board's verified logic level and pin assignments. Leave the UART power pin disconnected and power the router normally.
