# Installing OpenWrt on the Archer C3200

This guide targets the **TP-Link Archer C3200(CA) Ver: 1.0** with CFE 7.14.43.25, 16 MiB SPI NOR, and Canadian stock firmware 160116. It installs OpenWrt 25.12.6. The regular stock web page checks a vendor signature, so this procedure starts with a local UART console and Ethernet RAM rescue. [Board and restore test](docs/22-stock-recovery-and-install.md)

Use one Windows or Linux computer with a UART adapter, an Ethernet port, Python 3.10 or newer, and OpenSSH client tools (`ssh` and `ssh-keygen`). The included `install/images/` directory has the two tested images and `SHA256SUMS`. Start in the extracted repository folder and use the commands for your OS throughout.

## 1. Set up the install computer

The Archer uses **3.3 V TTL logic** and the UART console runs at **115200 8N1**. Use a 3.3 V USB-to-TTL adapter or level-shift the included [Arduino Mega bridge](Arduino/hh4000_bridge/hh4000_bridge.ino) to 3.3 V on the router side. Power the router from its normal supply.

Match the header orientation to the photos. RX and TX are labeled from the router's perspective. The square pad is TX.

| Router pad | Connect to |
| --- | --- |
| VCC | **Leave disconnected** |
| GND | Adapter GND |
| RX | Adapter TX |
| TX (square pad) | Adapter RX |

<a href="assets/uart-header-location.jpg"><img src="assets/uart-header-location.jpg" width="640" alt="Archer C3200 PCB showing the location of the labeled UART header"></a>

<a href="assets/uart-pinout.jpg"><img src="assets/uart-pinout.jpg" width="300" alt="Close-up of the Archer UART pads labeled VCC, GND, RX, and TX, with TX on the square pad"></a>

Connect the computer directly to an Archer LAN jack. The tested rescue LAN jack is `swp1`. Configure that computer adapter as `192.168.1.2/24` with its gateway empty. In Windows use the adapter's IPv4 settings. On Linux use the connection editor for the wired adapter. CFE and the rescue LAN use `192.168.1.1`.

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r install/requirements.txt
.\.venv\Scripts\python.exe install/archer_install.py verify
```

**Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r install/requirements.txt
.venv/bin/python install/archer_install.py verify
```

## 2. Load the rescue image over Ethernet

Run the TFTP command in its own terminal. It serves `rescue.bin` on the direct Ethernet address. If your host firewall needs a rule, allow UDP 69 from `192.168.1.1` to `192.168.1.2` on the wired lab link for this transfer.

**Windows**

```powershell
.\.venv\Scripts\python.exe install/archer_install.py serve
```

**Linux**

```sh
sudo .venv/bin/python install/archer_install.py serve
```

In another terminal open the console. Substitute your actual port for the example. Linux may require that your user have the distribution's normal serial-device access.

```powershell
.\.venv\Scripts\python.exe -m serial.tools.miniterm COM3 115200 --eol CR --raw
```

```sh
.venv/bin/python -m serial.tools.miniterm /dev/ttyUSB0 115200 --eol CR --raw
```

Power on the router and send Ctrl+C during the CFE banner. Wait for `CFE>`. Enter commands one at a time, checking their echo and the prompt. Pace pasted text if the Arduino bridge drops characters.

```text
ifconfig eth0 -addr=192.168.1.1 -mask=255.255.255.0
boot -raw -tftp -addr=0x00008000 -max=0x00ef8000 192.168.1.2:rescue.bin
```

The bundled image transfers 7,794,895 bytes and starts at `0x00008000`. Wait for the OpenWrt rescue shell on UART. Stop the host TFTP listener after the transfer.

## 3. Verify rescue and set up authenticated Ethernet transfer

At the rescue shell use `mount`, `cat /proc/mtd`, and `dmesg | grep os-area`. The root is `tmpfs`. The four MTD devices are `boot`, `os-area`, `reserved`, and `nvram` in that order. `os-area` spans 0x040000 through 0xfcffff and is the only writable MTD. The staging helper rechecks the live layout.

Generate a temporary client key with an empty passphrase in the install folder's `session` directory. Display only its public key.

**Windows**

```powershell
New-Item -ItemType Directory -Force install/session
ssh-keygen -t ed25519 -f install/session/rescue-client
Get-Content install/session/rescue-client.pub
```

**Linux**

```sh
mkdir -p install/session
ssh-keygen -t ed25519 -f install/session/rescue-client
cat install/session/rescue-client.pub
```

Run these commands over UART. Replace `CLIENT_KEY_DATA` with the data from the client's public key. The key type and data are the first two fields in the OpenSSH public key line.

```sh
uci set network.lan.device=swp1
uci set dhcp.lan.ignore=1
uci commit
/etc/init.d/network reload

mkdir -p /etc/dropbear
printf '%s\n' 'ssh-ed25519 CLIENT_KEY_DATA' > /etc/dropbear/authorized_keys
chmod 600 /etc/dropbear/authorized_keys
dropbearkey -t ed25519 -f /tmp/rescue-host
dropbearkey -y -f /tmp/rescue-host
dropbear -r /tmp/rescue-host -s -j -k -P /tmp/rescue-dropbear.pid -p 192.168.1.1:2222
nft insert rule inet fw4 input iifname swp1 ip saddr 192.168.1.2 ip daddr 192.168.1.1 tcp dport 2222 accept
```

On the install computer create a plain-text file named `install/session/rescue-known-hosts`. Use the **router host key** from the `dropbearkey -y` output for the line below.

```text
[192.168.1.1]:2222 ssh-ed25519 ROUTER_HOST_KEY_DATA
```

The listener and the router-side keys live in rescue RAM. A fresh rescue boot creates a new session, so pin its new host key from UART.

## 4. Back up stock and stage the OpenWrt image

Run `stage` on the install computer. Give it a new private backup directory. The helper verifies the rescue layout, saves two independent 16 MiB reads, compares them, and checks the original Canadian 160116 firmware. It extracts the stock restore file into the private directory and stages OpenWrt in RAM over SSH.

**Windows**

```powershell
.\.venv\Scripts\python.exe install/archer_install.py stage --backup ../Archer-C3200-stock-backup
```

**Linux**

```sh
.venv/bin/python install/archer_install.py stage --backup ../Archer-C3200-stock-backup
```

Keep that backup with the verified rescue image. Note the **Payload SHA-256** and **Expected full flash SHA-256** printed by the helper. The helper leaves the flash write to the next step. If staging fails, resolve the reported mismatch before proceeding.

## 5. Write the firmware region

Back at the UART rescue shell, replace the placeholder with the full **Payload SHA-256** from staging. The checks must succeed before the write starts.

```sh
payload=/tmp/openwrt-os-area.bin
expected=PASTE_PAYLOAD_SHA256
test "$(cat /sys/class/mtd/mtd1/name)" = os-area &&
test "$(cat /sys/class/mtd/mtd1/size)" = 16318464 &&
test "$(cat /sys/class/mtd/mtd1/erasesize)" = 65536 &&
test "$(cat /sys/class/mtd/mtd1/flags)" = 0xc00 &&
test "$(sha256sum "$payload" | cut -d ' ' -f1)" = "$expected" &&
mtd write "$payload" /dev/mtd1
```

Wait for the write to finish, then read back the result.

```sh
sha256sum /dev/mtd1
cat /dev/mtd0 /dev/mtd1 /dev/mtd2 /dev/mtd3 | sha256sum
```

The partition hash must equal the payload hash. The full-chip hash must match the expected full flash hash from staging. If either differs, remain in rescue and recover from the verified backup. After both match, run `reboot` and let CFE boot normally.

## 6. Verify OpenWrt and keep recovery available

Check for OpenWrt 25.12.6 and Linux 6.12.112 on UART. Confirm SquashFS on `/rom`, JFFS2 on `/overlay`, and [LuCI on the wired LAN](http://192.168.1.1/). Verify settings persist across a normal restart. The tested overlay had about 6.5 MiB free. Keep the original backup and remove the temporary TFTP firewall rule after installation.

To restore stock, boot the same rescue image, configure the temporary SSH listener, then run the same stage command with `stage-restore` in place of `stage` and the path of the existing private backup. It verifies that the protected flash still belongs to that backup and stages `/tmp/stock-os-area.bin`. Repeat the guarded write step with that path and its expected hash. Verify the full-chip readback before rebooting to stock.

The included image is a first-install payload for the tested rescue layout. LuCI sysupgrade support for this board remains pending. The [research index](docs/README.md) has the build and boot evidence.
