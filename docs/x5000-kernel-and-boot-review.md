# X5000 kernel and Linux boot review

Reviewed 2026-11-27. This prepares later X5000 work; no firmware, media, running
build, or board configuration was changed. Actual Linux Boot menu target
(A1222 or X5000) still needs confirmation before board-specific implementation.

## Retained inputs

R730 mirror: `/srv/data3/x5000-mirror/`.
Maintainer: https://github.com/chzigotzky/kernels .
Selected release: `v7.4.0-rc4`, the inspected latest release with an explicitly
X1000/e5500-labelled asset. Newer `-2`/`-3` assets inspected were X1000-labelled.
This is a release candidate reference, not a selected distribution baseline.

Extracted e5500 inputs and SHA256 manifest:
`review/kernel-v7.4.0-rc4/`. The exact release archive includes its own config,
DTS sources, uImage and P5020/P5040 DTBs. Prefer these artifact-associated inputs
over assuming the repository branch tip reproduced a published binary.
Branches `4_19`, `5_10`, `6_12`, and `main` are mirrored with history; review
commit IDs are retained beside the extracted inputs.

## Architecture and patch findings

The reviewed e5500 config selects PPC64, Book3E, big endian and ELFv1, with
COMPAT and COMPAT_BINFMT_ELF enabled. This explains how a 64-bit X5000 kernel
supports a 32-bit PPC userland. It is not an e500v2 SPE kernel configuration.

| History | X5000/e5500 material | Relevance |
| --- | --- | --- |
| 4.19 branch | Cyrus patch touches P5020 DTS, corenet board matching and Freescale PCI | Compare board recognition/PCI history against exact newer source; not a patch to replay blindly |
| 5.10 branch | `dpaa-v2.patch` changes `lib/bitmap.c`, removing 64-bit BE word-pair indexing in `bitmap_parse` | Despite filename, not a driver-only change; version-specific global bitmap semantics require review |
| 6.12 branch | e5500 config, P5020/P5040 DTS and include files; listed downstream patches are X1000-specific | Do not import X1000 PCI/DT changes into Cyrus/Tabor by association |
| 7.4-rc4 | e5500 Matrox G200 PInS-ROM discovery patch for non-x86 | Applies to that GPU path; no evidence it fixes Radeon or our current pointer issue |

The maintained changelog says the earlier `fman_dtsec.c-v3.patch` is no longer
needed in the 7.2-rc5 context. Patch absence can mean upstream integration;
compare the owning source before restoring a historical patch.

Boot-critical reviewed config enables SATA/AHCI/FSL SATA, USB storage, ext4,
VFAT, devtmpfs auto-mount, serial8250 console, FMan and DPAA Ethernet built in.
It accepts bootloader command-line arguments; serial default is ttyS0,115200.
The actual package's e5500 config and Git config remain separate provenance
inputs; these flags were inspected in the Git release config.

## Actual boot files

| Board | Kernel | Device tree |
| --- | --- | --- |
| X5000/020, P5020 | `e5500/uImage-7.4` | `e5500/dtbs/X5000_20/cyrus-p5020.dtb` |
| X5000/040, P5040 | same e5500 image | `e5500/dtbs/X5000_40/cyrus-p5040.dtb` |

The uImage is 12,189,492 bytes, a gzip-compressed PowerPC Linux kernel named
`Linux-7.4.0-rc4-powerpc64-smp`. Legacy header and payload CRC32 both verify.
Header load and entry addresses are zero; these are not the address at which
U-Boot should necessarily stage the compressed file. Verify available RAM,
reserved areas, decompression workspace and non-overlap before choosing staging
addresses. Do not reuse old blog addresses without that check.

Install the matching module tree under the exact kernel release and retain the
required firmware. A copied kernel/DTB alone does not establish a usable system.

## Linux Boot menu implementation gates

The historical guide is evidence of a successful setup, but its final command
examples contain transcription errors: `mem3500M` lacks `=`,
`radeon.pci_gen2` differs from `radeon.pcie_gen2`, and several final `bootm`
addresses differ from the earlier load sequence. It also mixes live-media
`boot=casper` arguments into installed-root examples. Do not copy those lines.

1. Capture the actual board/firmware version and existing environment/menu:
   `version`, `printenv`, `bdinfo`, and available load/boot command help.
2. Inspect actual USB/SATA enumeration and the FAT boot partition contents.
   U-Boot disk/partition numbers are not Linux `/dev/sdX` names.
3. Verify correct board DTB, image format, files and hashes; select staging
   addresses from the real memory map. Confirm legacy-image support for uImage.
4. Identify the installed root filesystem by UUID/PARTUUID. Verify whether this
   kernel/root needs an initramfs and that firmware accepts its image format.
   Preserve the appropriate live-image arguments only for live-media boots.
5. Test one temporary manual boot with serial capture. Legacy syntax is
   `bootm KERNEL_ADDR INITRD_ADDR FDT_ADDR`, or
   `bootm KERNEL_ADDR - FDT_ADDR` without an initramfs. These are symbolic
   placeholders, not ready-to-paste board addresses.
6. Validate root mount, serial/SSH recovery and required services. Only then
   map the proven load/boot sequence to the existing Linux Boot menu variable.
   Persistent environment updates require the confirmed board-specific plan;
   this review did not execute `saveenv` or alter boot defaults.

An X5000 Linux Boot entry must use Cyrus assets. An A1222 entry must use the
qualified Tabor kernel/DTB, its storage identity and existing boot workflow.
Shared U-Boot syntax does not make their hardware configuration interchangeable.

Sources:
- https://amigax5000.wordpress.com/2017/07/23/installing-linux-on-the-x5000/
- https://github.com/chzigotzky/kernels/tree/v7.4.0-rc4
- https://docs.u-boot.org/en/latest/usage/cmd/bootm.html
- https://docs.u-boot.org/en/latest/usage/cmd/printenv.html

## Graphics history follow-up

Compared e5500 configs at branches 4_19, 5_10, 6_12 and release v7.4.0-rc4:
all inspected configs enable DRM_RADEON and explicitly disable DRM_AMDGPU.
Consequently these configs do not establish working Polaris/AMDGPU support.
Our Polaris work remains its own reference; this is no evidence for replacing it.

Historical Git commits do retain relevant Radeon regression fixes:
- `fedfe3b`: GEM object callbacks moved from a particular GEM creation path into
  Radeon BO creation, covering other callers.
- `1ceb229`: encoder clone mask includes the encoder itself.
- `585db52`: preserve framebuffer format information through creation helpers.
- `9496029`: removes that framebuffer patch because upstream DRM incorporated it.
- `206c0b0` and `6b5ae4a`: remove earlier GEM/connectors/encoder fixes after
  upstream inclusion, with upstream commit links in their messages.

These fixes explain why branch-tip patch lists alone were insufficient. Their
presence in our exact kernel and any analogous AMDGPU bug remain to be checked;
no patch has been transplanted and no new GPU runtime pass is claimed.

Live Firefox log checked on 2026-11-27 still ends at the recorded 2026-11-26
16:05 source/object-directory failure. Archive/source review is progress in
preparation, not progress of that browser compilation.
