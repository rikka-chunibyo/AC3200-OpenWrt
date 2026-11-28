#!/usr/bin/env python3
"""Build the Archer C3200 images on Linux or WSL."""

import argparse
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from assemble import assemble, factory_image

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build"
OPENWRT_URL = "https://github.com/openwrt/openwrt.git"
OPENWRT_TAG = "v25.12.6"
OPENWRT_REVISION = "64900e756efa667774214f9c6b17c113222e01f7"
FACTORY_URL = "https://static.tp-link.com/2017/201711/20171122/ArcherC3200%28CA%29_V1_160116.zip"


def check_revision(tree):
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"],
                                       cwd=tree, text=True).strip()
    if revision != OPENWRT_REVISION:
        raise ValueError(f"Expected OpenWrt {OPENWRT_REVISION} in {tree}")


def prepare_tree(build):
    tree = build / "openwrt"
    if not tree.exists():
        with TemporaryDirectory(dir=build) as directory:
            clone = Path(directory) / "openwrt"
            subprocess.run(["git", "clone", "--depth", "1", "--branch", OPENWRT_TAG,
                            OPENWRT_URL, str(clone)], check=True)
            check_revision(clone)
            clone.rename(tree)
    else:
        check_revision(tree)
    patch = HERE / "patches/0001-archer-c3200-ca-v1.patch"
    applied = subprocess.run(["git", "apply", "--reverse", "--check", str(patch)],
                             cwd=tree, capture_output=True).returncode == 0
    if not applied:
        subprocess.run(["git", "apply", str(patch)], cwd=tree, check=True)
    shutil.copyfile(HERE / "feeds.conf", tree / "feeds.conf")
    subprocess.run(["./scripts/feeds", "update", "-a"], cwd=tree, check=True)
    subprocess.run(["./scripts/feeds", "install", "-a"], cwd=tree, check=True)
    # Feed updates refresh .config before new feed packages are visible.
    shutil.copyfile(HERE / "archer-c3200.config", tree / ".config")
    subprocess.run(["make", "defconfig"], cwd=tree, check=True)
    return tree


def fetch_factory(build):
    archive = build / "ArcherC3200-CA-v1-160116.zip"
    if not archive.exists():
        print("Downloading Canadian 160116 factory reference", flush=True)
        with TemporaryDirectory(dir=build) as directory:
            download = Path(directory) / archive.name
            with urlopen(FACTORY_URL, timeout=60) as response, download.open("wb") as output:
                shutil.copyfileobj(response, output)
            factory_image(download)
            download.rename(archive)
    return archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--factory-zip", type=Path, help="use an existing official factory ZIP")
    parser.add_argument("--output", type=Path, default=BUILD / "images",
                        help="new image directory, default build/images")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")
    output = args.output.resolve()
    if output.exists():
        parser.error("choose a new output directory with --output")
    BUILD.mkdir(parents=True, exist_ok=True)

    try:
        with (BUILD / ".archer-build.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                parser.exit(1, "Another Archer build is running in this checkout.\n")
            factory = args.factory_zip or fetch_factory(BUILD)
            factory_image(factory)
            tree = prepare_tree(BUILD)
            subprocess.run(["make", f"-j{args.jobs}"], cwd=tree, check=True)
            output.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=output.parent) as directory:
                images = Path(directory) / "images"
                assemble(tree, factory.resolve(), images)
                if output.exists():
                    raise FileExistsError(output)
                images.rename(output)
            print(f"Images and checksums are in {output}")
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
