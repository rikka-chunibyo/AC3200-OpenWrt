# Building the Archer images

The supplied images install from Windows or Linux using the [install guide](../../INSTALL.md). A build uses a Linux host with the OpenWrt build prerequisites and the device-tree compiler tools `fdtget` and `fdtput`. WSL is an option if building on a Windows machine. [Upstream build prerequisites](https://openwrt.org/docs/guide-developer/toolchain/install-buildsystem)

Use a clean checkout for the pinned OpenWrt v25.12.6 source. The patch adds the Archer profile and device tree. The feed file records the LuCI and packages commits used for the tested build. Run these commands from the root of this repository.

```sh
git clone https://github.com/openwrt/openwrt.git build/openwrt
git -C build/openwrt checkout --detach 64900e756efa667774214f9c6b17c113222e01f7
git -C build/openwrt apply "$PWD/src/openwrt/patches/0001-archer-c3200-ca-v1.patch"
cp src/openwrt/feeds.conf build/openwrt/feeds.conf
cp src/openwrt/archer-c3200.config build/openwrt/.config
(
  cd build/openwrt
  ./scripts/feeds update -a
  ./scripts/feeds install -a
  make defconfig
  make -j"$(nproc)"
)
```

Download the Canadian 160116 archive directly from TP-Link and retain its ZIP. The SHA-256 of the official ZIP used during development was `56743727d28f140f752cf18b006133d1a529a54b93f70b90ee71eee1a4907a0c`. Assemble into a new directory and check the manifest. [Official Canadian v1 download](https://www.tp-link.com/ca/support/download/archer-c3200/v1/#Firmware)

```sh
python3 src/openwrt/assemble.py build/openwrt /path/to/ArcherC3200-CA-v1-160116.zip build/images
(cd build/images && sha256sum -c SHA256SUMS)
```

The assembler reads the official download's 512-byte kernel prefix and uses the compiled OpenWrt kernel and filesystem for the payload. It writes the RAM rescue, flash image, and manifest. Compilers, timestamps, and package provenance can change hashes between builds. The included install images are the matched hardware-tested artifacts. Test a rebuilt image before using it for a persistent install.

## Sources and licenses

The OpenWrt source revision, config, patch, and feed revisions above identify the build inputs. The tested images used the official OpenWrt 25.12.6 Cortex-A9 GCC 14.3.0 musl toolchain. The Broadcom radio firmware comes from OpenWrt's linux-firmware package. [Broadcom firmware terms](../../LICENSES/LICENCE.broadcom_bcm43xx) The device tree carries its upstream license notice. The Arduino bridge files retain their original headers and come from the same project as the [HH4000-OpenWrt bridge](https://github.com/rikka-chunibyo/HH4000-OpenWrt/tree/main/Arduino). [OpenWrt source](https://github.com/openwrt/openwrt/tree/v25.12.6) / [License texts](../../LICENSES/)
