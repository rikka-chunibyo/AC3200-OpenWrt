#!/usr/bin/env python3
"""Verify and stage a C3200 image from a Windows or Linux install host."""

import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

INSTALL = Path(__file__).resolve().parent
IMAGES = INSTALL / "images"
SESSION = INSTALL / "session"
FIRST = 0x040000
LAST = 0xFD0000
FLASH_SIZE = 0x1000000
STOCK_FINGERPRINT = "1eec58bebe2c7c5156d6dd37b554021dadf5d6e3584e0c9596fd3955d76a9370"
RESCUE = "rescue.bin"
FIRMWARE = "openwrt-os-area.bin"
STOCK = "stock-os-area.bin"
READ_SPI = "cat /dev/mtd0 /dev/mtd1 /dev/mtd2 /dev/mtd3"
READ_PROTECTED = "cat /dev/mtd0 /dev/mtd2 /dev/mtd3"

CHECK_RESCUE = """
set -eu
test "$(awk '$2 == "/" {print $3}' /proc/mounts)" = tmpfs
test "$(awk 'END {print NR}' /proc/mtd)" = 5
check_device() {
    node="/sys/class/mtd/mtd$1"
    test "$(cat "$node/name")" = "$2"
    test "$(cat "$node/size")" = "$3"
    test "$(cat "$node/erasesize")" = 65536
    test "$(cat "$node/flags")" = "$4"
}
check_device 0 boot 262144 0x800
check_device 1 os-area 16318464 0xc00
check_device 2 reserved 131072 0x800
check_device 3 nvram 65536 0x800
dmesg | grep -q '0x000000040000-0x000000fd0000 : "os-area"'
"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verified_images():
    manifest = {}
    for line in (IMAGES / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        expected, name = line.split()
        if name not in (RESCUE, FIRMWARE) or name in manifest:
            raise ValueError("Unexpected file in the image manifest")
        manifest[name] = expected
    if set(manifest) != {RESCUE, FIRMWARE}:
        raise ValueError("The manifest must describe both installation images")

    images = {}
    for name in (RESCUE, FIRMWARE):
        data = (IMAGES / name).read_bytes()
        if digest(data) != manifest[name]:
            raise ValueError(f"SHA-256 mismatch for {name}")
        images[name] = data
    if len(images[FIRMWARE]) != LAST - FIRST or not 0 < len(images[RESCUE]) <= 0x00EF8000:
        raise ValueError("Unexpected image size")
    return images


def serve():
    import tftpy

    rescue = verified_images()[RESCUE]
    with TemporaryDirectory(prefix="archer-tftp-") as tmp:
        (Path(tmp) / RESCUE).write_bytes(rescue)
        print("Serving rescue.bin on 192.168.1.2:69", flush=True)
        tftpy.TftpServer(tmp).listen("192.168.1.2", 69)


def ssh_arguments():
    if not shutil.which("ssh"):
        raise ValueError("Install an OpenSSH client and make ssh available on PATH")
    key = SESSION / "rescue-client"
    hosts = SESSION / "rescue-known-hosts"
    if not key.is_file() or not hosts.is_file():
        raise ValueError("Set up the temporary rescue SSH keys first")
    return [
        "ssh", "-T", "-p", "2222", "-i", key.name,
        "-o", f"UserKnownHostsFile={hosts.name}",
        "-o", "StrictHostKeyChecking=yes",
        "-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes",
        "-o", "ConnectTimeout=7", "root@192.168.1.1",
    ]


def validate_stock(original):
    if len(original) != FLASH_SIZE or digest(original[FIRST:0xFC0000]) != STOCK_FINGERPRINT:
        raise ValueError("Saved SPI bytes differ from the tested Canadian 160116 stock firmware")


def save_backup(ssh, backup):
    backup.mkdir(mode=0o700, parents=True, exist_ok=False)
    full = backup / "spi-full.raw.bin"
    second = backup / "spi-full.second.bin"
    for path in (full, second):
        with path.open("xb") as output:
            subprocess.run(ssh + [READ_SPI], stdout=output, cwd=SESSION, timeout=180, check=True)
    original = full.read_bytes()
    if original != second.read_bytes():
        raise ValueError("The full SPI reads differ")
    validate_stock(original)
    restore = original[FIRST:LAST]
    (backup / STOCK).write_bytes(restore)
    (backup / "SHA256SUMS").write_text(
        f"{digest(original)}  {full.name}\n"
        f"{digest(original)}  {second.name}\n"
        f"{digest(restore)}  {STOCK}\n", encoding="ascii",
    )
    print(f"Verified backup saved to {backup.resolve()}")
    return original


def load_backup(ssh, backup):
    original = (backup / "spi-full.raw.bin").read_bytes()
    validate_stock(original)
    restore = (backup / STOCK).read_bytes()
    if original != (backup / "spi-full.second.bin").read_bytes() or restore != original[FIRST:LAST]:
        raise ValueError("The saved stock backup files do not agree")
    protected = subprocess.check_output(ssh + [READ_PROTECTED], cwd=SESSION, timeout=90)
    if protected != original[:FIRST] + original[LAST:]:
        raise ValueError("The protected flash bytes differ from this backup")
    return original


def stage(backup, restore):
    images = verified_images()
    ssh = ssh_arguments()
    subprocess.run(ssh + [CHECK_RESCUE], cwd=SESSION, timeout=30, check=True)
    if restore:
        original = load_backup(ssh, backup)
        name, payload = STOCK, original[FIRST:LAST]
    else:
        original = save_backup(ssh, backup)
        name, payload = FIRMWARE, images[FIRMWARE]
    remote = "/tmp/" + name
    subprocess.run(ssh + ["cat > " + remote], input=payload, cwd=SESSION, timeout=180, check=True)
    readback = subprocess.check_output(ssh + ["sha256sum " + remote], cwd=SESSION, text=True, timeout=90)
    expected = digest(payload)
    if not readback.split() or readback.split()[0] != expected:
        raise ValueError("Staged image hash differs from the local hash")
    print("Verified RAM payload", remote)
    print("Payload SHA-256", expected)
    print("Expected full flash SHA-256", digest(original[:FIRST] + payload + original[LAST:]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("verify", help="check the bundled image hashes")
    actions.add_parser("serve", help="serve only the rescue image on the Ethernet lab address")
    for action in ("stage", "stage-restore"):
        sub = actions.add_parser(action, help="verify the rescue map and copy the selected image into RAM")
        sub.add_argument("--backup", type=Path, required=True, help="private original backup directory")
    args = parser.parse_args()
    try:
        if args.action == "verify":
            for name, data in verified_images().items():
                print(digest(data), name)
        elif args.action == "serve":
            serve()
        else:
            stage(args.backup, restore=args.action == "stage-restore")
    except KeyboardInterrupt:
        return
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
