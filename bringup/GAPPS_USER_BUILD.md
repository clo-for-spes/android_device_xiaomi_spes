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
is needed. Sync and final build results are pending.

The prior December 19 vanilla userdebug artifacts remain available while
this build is prepared. All commits are local; no upstream push is performed.
