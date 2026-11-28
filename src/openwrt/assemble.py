#!/usr/bin/env python3
"""Assemble install images from a compiled OpenWrt tree and the public TP-Link ZIP."""

import argparse
import hashlib
import lzma
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import zipfile

FACTORY = "9687a63ca238f04f45e8ce25de8ac88b92ea3313fcf8c8197f397264af9ea281"
FIRMWARE_START = 0x040000
KERNEL_START = 0x040200
ROOTFS_START = 0x440000
FIRMWARE_END = 0xFD0000


def run(*args):
    subprocess.run(args, check=True)


def read(*args):
    return subprocess.check_output(args, text=True).strip()


def set_fdt(file, kind, node, name, *values):
    run("fdtput", "-t", kind, file, node, name, *values)


def find_partitions(dtb):
    nodes = read("fdtget", "-l", dtb, "/").splitlines()
    candidates = [f"/{node}/flash@0/partitions" for node in nodes]
    for node in candidates:
        result = subprocess.run(["fdtget", "-t", "s", dtb, node, "compatible"],
                                capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip() == "fixed-partitions":
            return node
    raise ValueError("Archer SPI device-tree partitions were not found")


def factory_image(path):
    with zipfile.ZipFile(path) as archive:
        firmware = [name for name in archive.namelist() if name.endswith(".bin")]
        if len(firmware) != 1:
            raise ValueError("Expected the Canadian C3200 v1 160116 factory ZIP")
        data = archive.read(firmware[0])
    if hashlib.sha256(data).hexdigest() != FACTORY:
        raise ValueError("Factory BIN hash differs from the Canadian 160116 reference")
    return data[512:]


def make_device_trees(build, scratch):
    original = scratch / "base.dtb"
    original.write_bytes((build / "image-bcm4709-tplink-archer-c3200-v1.dtb").read_bytes())
    partitions = find_partitions(original)
    kernel = f"{partitions}/partition@40000"
    stock_root = f"{partitions}/partition@1b0000"
    run("fdtput", "-r", original, stock_root)

    rescue = scratch / "rescue.dtb"
    rescue.write_bytes(original.read_bytes())
    set_fdt(rescue, "s", kernel, "label", "os-area")
    set_fdt(rescue, "x", kernel, "reg", "40000", "f90000")
    run("fdtput", "-d", rescue, kernel, "read-only")

    installed = scratch / "flash.dtb"
    installed.write_bytes(original.read_bytes())
    set_fdt(installed, "x", kernel, "reg", "40000", "400000")
    root = f"{partitions}/partition@440000"
    run("fdtput", "-c", installed, root)
    set_fdt(installed, "s", root, "label", "rootfs")
    set_fdt(installed, "x", root, "reg", "440000", "b90000")
    set_fdt(installed, "s", "/chosen", "bootargs",
            "console=ttyS0,115200 rootfstype=squashfs rootwait")
    return rescue.read_bytes(), installed.read_bytes()


def make_rootfs(build_tree, tools, scratch):
    root = scratch / "root"
    run("cp", "-a", build_tree, root)
    interfaces = root / "etc/board.d/02_network"
    text = interfaces.read_text()
    switch = '\tcase "$board" in\n'
    case = (
        '\ttplink,archer-c3200-v1)\n'
        '\t\tucidef_set_interfaces_lan_wan "swp1 swp2 swp3 swp4" "swp0"\n'
        '\t\t;;\n'
    )
    if switch not in text:
        raise ValueError("The pinned bcm53xx board setup was not found")
    interfaces.write_text(text.replace(switch, switch + case, 1))
    squash = scratch / "root.squashfs"
    run(tools / "mksquashfs4", root, squash, "-noappend", "-nopad", "-all-root",
        "-comp", "xz", "-b", "262144", "-processors", "8")
    data = squash.read_bytes()
    if data[:4] != b"hsqs":
        raise ValueError("SquashFS assembly failed")
    return data


def assemble(tree, factory, out):
    (build,) = (tree / "build_dir").glob("target-*/linux-bcm53xx_generic")
    root = build.parent / "root-bcm53xx"
    tools = tree / "staging_dir/host/bin"
    reference = factory_image(factory)
    out.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as directory:
        tmp = Path(directory)
        rescue_dtb, flash_dtb = make_device_trees(build, tmp)
        rescue = (build / "zImage-initramfs").read_bytes() + rescue_dtb
        plain = tmp / "kernel.zimage"
        plain.write_bytes((build / "zImage").read_bytes() + flash_dtb)
        packed = tmp / "kernel.lzma"
        run(tools / "lzma", "e", plain, "-d16", packed)
        kernel = packed.read_bytes()
        if (kernel[:5] != reference[KERNEL_START:KERNEL_START + 5] or
                lzma.decompress(kernel, format=lzma.FORMAT_ALONE) != plain.read_bytes()):
            raise ValueError("Kernel encoding does not match the expected CFE format")
        rootfs = make_rootfs(root, tools, tmp)
        if KERNEL_START + len(kernel) > ROOTFS_START or ROOTFS_START + len(rootfs) >= FIRMWARE_END:
            raise ValueError("The kernel or SquashFS exceeds the Archer flash bounds")
        if len(rescue) > 0x00EF8000:
            raise ValueError("The rescue image exceeds the tested CFE load limit")
        image = bytearray(b"\xff" * (FIRMWARE_END - FIRMWARE_START))
        image[:512] = reference[FIRMWARE_START:KERNEL_START]
        image[512:512 + len(kernel)] = kernel
        offset = ROOTFS_START - FIRMWARE_START
        image[offset:offset + len(rootfs)] = rootfs
        sums = []
        for name, data in (("rescue.bin", rescue), ("openwrt-os-area.bin", image)):
            (out / name).write_bytes(data)
            sums.append(f"{hashlib.sha256(data).hexdigest()}  {name}\n")
        (out / "SHA256SUMS").write_text("".join(sums), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("openwrt", type=Path, help="configured and compiled OpenWrt source directory")
    parser.add_argument("factory_zip", type=Path, help="official Archer C3200(CA) v1 160116 ZIP")
    parser.add_argument("output", type=Path, help="new output directory")
    args = parser.parse_args()
    assemble(args.openwrt.resolve(), args.factory_zip.resolve(), args.output.resolve())
