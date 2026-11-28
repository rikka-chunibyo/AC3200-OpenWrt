# Building the Archer images

On Linux or WSL, install the OpenWrt build prerequisites and the device-tree compiler tools `fdtget` and `fdtput`. Start from this checkout on the Linux filesystem. [Upstream build prerequisites](https://openwrt.org/docs/guide-developer/toolchain/install-buildsystem)

```sh
python3 src/openwrt/build.py
```

The builder fetches OpenWrt v25.12.6 at the pinned revision, the pinned LuCI and packages feeds, and the official Canadian 160116 factory ZIP. OpenWrt downloads the sources for the packages selected by `archer-c3200.config`. The builder applies the Archer patch, compiles the selected profile, and puts `rescue.bin`, `openwrt-os-area.bin`, and `SHA256SUMS` in `build/images/`.

To use fewer cores or reuse your own copy of the factory ZIP, pass `--jobs` or `--factory-zip`. A repeat build can reuse the upstream checkout and its download cache. Choose a new image directory with `--output`.

```sh
python3 src/openwrt/build.py --jobs 4 --factory-zip /path/to/ArcherC3200-CA-v1-160116.zip --output build/images-next
(cd build/images-next && sha256sum -c SHA256SUMS)
```

The assembler verifies the BIN inside the official ZIP and reads its 512-byte kernel prefix. It uses the compiled OpenWrt kernel and filesystem for the payload. Compilers and timestamps can change hashes between builds. The included install images are the matched hardware-tested artifacts. Test a rebuilt image before using it for a persistent install. [Official Canadian v1 firmware](https://www.tp-link.com/ca/support/download/archer-c3200/v1/#Firmware) / [Install guide](../../INSTALL.md)

## Sources and licenses

The OpenWrt source revision in `build.py`, config, patch, and feed revisions identify the build inputs. The tested images used the official OpenWrt 25.12.6 Cortex-A9 GCC 14.3.0 musl toolchain. The Broadcom radio firmware comes from OpenWrt's linux-firmware package. [Broadcom firmware terms](../../LICENSES/LICENCE.broadcom_bcm43xx) The device tree carries its upstream license notice. The Arduino bridge files retain their original headers and come from the same project as the [HH4000-OpenWrt bridge](https://github.com/rikka-chunibyo/HH4000-OpenWrt/tree/main/Arduino). [OpenWrt source](https://github.com/openwrt/openwrt/tree/v25.12.6) / [License texts](../../LICENSES/)
