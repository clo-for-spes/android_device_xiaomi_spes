# PenguinOS spes GApps production user build

User requested bundled Google apps, then specified the production user
variant and maintainer display name Chosumoru X Sehraan.

## Device changes

Enable GMS through TARGET_DISABLES_GMS=false before aospa-target.mk, which
inherits vendor/gms/products/gms.mk, vendor/gms/common/common-vendor.mk and
vendor/google/pixel/config.mk. These are the base PenguinOS conventions;
no external GApps distribution is substituted. Register
penguin_spes-cp2a-user in AndroidProducts.mk. Commit de1731d includes a
reproducible bringup/build-gapps-user.sh sourcing rbe_auto and building the
full otapackage. Root build-spes-gapps-user.sh is the active host entrypoint.

Settings reads R.string.penguin_maintainer. The existing SpesSettingsOverlay
now overrides that resource with exactly Chosumoru X Sehraan (538d7ae).
The Settings maintainer controller and official-status checks are unchanged.

Existing spes hardware, Android 17 networking and native-zygote compatibility
fixes remain included. The user variant should set ro.build.type=user,
ro.debuggable=0 and enforcing SELinux. Production boot and functionality
require a new phone test; neither performance nor hardware is claimed verified
by changing the build variant.

## Missing dependency sync

The workspace lacked vendor/gms. The unchanged base penguin.xml explicitly
selects Codeberg PenguinOS/android_vendor_gms, branch celerity, clone-depth 1.
It also selects Project-PenguinOS/android_vendor_google_pixel, celerity.
Run repo sync -c -j8 --no-clone-bundle vendor/gms vendor/google/pixel and
record output in spes-gapps-sync.log. No full-tree sync or base-manifest edit
is needed. Sync completed successfully. GMS is at 0f51a54 and Pixel at b901073.
Final build succeeded; see the result below.

The prior December 19 vanilla userdebug artifacts remain available while
this build is prepared. All commits are local; no upstream push is performed.

## First full build failure and retry

The first GApps pass ran 41:59 with 20941 remote executions and 7907
cache hits. The stock lunch/barista path did not export AOSPA_BUILD after
its duplicate-manifest sync failure. Consequently core/config.mk skipped
BoardConfigAOSPA.mk, so kernel scripts defaulted to ARCH=arm with LLVM
disabled. Kernel header generation failed, followed by dependent display
header errors. This is product selection, not missing hardware headers.

Device-local lunch wrapper commit 0e8bb54 now recognizes the user variant,
exports AOSPA_BUILD=spes before selection and bypasses barista for this
explicit local manifest, as it already did for userdebug/eng. The generated
duplicate baristablend manifest was moved aside. Retry started December 19
10:45 UTC using the unchanged full rbe_auto entrypoint. No generic GCC
installation or copied headers is used to hide the configuration error.

The corrected pass compiled successfully and reached image generation, then
e2fsdroid rejected /bt_firmware, an obsolete root symlink created by the
first misconfigured graph. AndroidBoardCommon.mk only creates these links
when TARGET_MOUNT_POINTS_SYMLINKS is not false; the restored PenguinOS board
configuration explicitly defaults it to false. Moved five stale output
links (bt_firmware, dcp_firmware, dsp, firmware, soccp_firmware) to
/tmp/spes-gapps-stale-root-links. Vendor mount points and source labels stay
intact. Retry full otapackage through rbe_auto; no policy workaround added.

## Successful build and image validation

Full rbe_auto otapackage completed at 2026-12-19 11:30:24 UTC, exit 0,
33:52 duration on final retry. Final retry downloaded 199.85 MB with one
cache hit; initial compilation used 20941 remote executions and 7907 cache
hits, followed by 193 remote executions on the kernel-selection retry.
Build log is spes-gapps-user-build.log, latest attempt console is
/tmp/spes-gapps-user-build-console.log.

ZIP integrity passes. Actual system.img reports ro.build.type=user,
ro.secure=1 and ro.debuggable=0. Compiled precompiled_sepolicy has zero
permissive domains. Existing Settings RRO contains Chosumoru X Sehraan.
Actual product.img contains Phonesky and PrebuiltGmsCoreVic plus its split
modules. Dynamic images total 6641852416 bytes, below the 9122611200-byte
group limit. Build VINTF, policy and APEX tests passed.

OTA payload boot and vendor_boot were extracted and their operation and
partition SHA256 values verified; both match target-files IMAGES byte for
byte. Extracted kernel matches output and remains known kernel #3,
4.19.325-vauxite, Dec 18 16:13:40, Clang 14.0.7. Vendor boot command line has
one androidboot.fstab_suffix=qcom and no permissive or eng-verbosity
parameters. Repaired camera plugin in actual vendor image has SHA256
fde856ab1e986e97753b749a783e1855e953b1c7b503efac8579a1ff5173eb03.
Native zygote library extracted from actual system image matches installed
build output, SHA256
195b34811219224056f6ea20ec86b894446ee91547c0b194a0a767b29cbbbf5e.

Full OTA PenguinOS-spes-Android17-GApps-user-20261219.zip
2588064707 bytes
SHA256 55481f96db46ea5947ae0e6a3a9cc7bf0cc1fcdb54f3dfb2af3669e59edf00f6

Image ZIP PenguinOS-spes-GApps-user-images-20261219.zip
41283456 bytes
SHA256 5a2e2bb2aca2da1d50beccbda0cacc5481a97e56f41e57ba599f29d8187d4520

Top-level boot.img 134217728 bytes, SHA256
7ca9970247ce42a63a16d37a594a2c24a1b3b03565a2291b74623394249a0314
Top-level vendor_boot.img 100663296 bytes, SHA256
365145993c71c8e7874706936db6b4ef9dbe7dc3a2dddbb45db9c4282f092ab7
Image ZIP integrity passes and includes SHA256SUMS.txt plus FLASH.txt.
Recovery is included in boot. Install full OTA before any matching images.
Repository test signing keys remain used; no production certification or
new phone/hardware test is claimed. Drive upload and remote checksum checks passed.

## Public downloads

PenguinOS-spes-Android17-GApps-user-20261219.zip
https://drive.google.com/file/d/1IzWw9MP2V3CWLUPtg95QfVAZDPodk17I/view

PenguinOS-spes-GApps-user-images-20261219.zip
https://drive.google.com/file/d/1yRiitiOizNp9gtAej1wdbCJtEzuJu-ym/view

Uploaded through rclone to gdrive:miku_servers/PenguinOS-spes. Both ZIPs
have SHA256 sidecars. Local and remote MD5 values match. Anonymous Drive
GET returned HTTP 200 with the expected filename for each public link.
Previous vanilla userdebug fallback files remain on Drive.
