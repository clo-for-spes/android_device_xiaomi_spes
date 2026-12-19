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
Final build results are pending.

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
