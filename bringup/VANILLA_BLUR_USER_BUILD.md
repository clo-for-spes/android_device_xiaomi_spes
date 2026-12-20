# Vanilla user build with device-declared blur

Set TARGET_DISABLES_GMS=true and TARGET_USES_BLUR=true in penguin_spes.mk
before aospa-target.mk inheritance. The existing vendor product gates its
blur defaults on TARGET_USES_BLUR, including ro.custom.blur.enable=true,
ro.surface_flinger.supports_background_blur=1 and ro.sf.blurs_are_expensive=1.
Use that convention without shared product edits or base-manifest changes.
Retain the existing 60px device shade/window/content blur RRO for Adreno 610.
Retain Chosumoru X Sehraan maintainer display and all committed hardware,
networking, policy and mapper-capacity fixes. Target penguin_spes-cp2a-user.

Run full otapackage through rbe_auto. Perform the standard installclean
before the flavor change to prevent stale installed GApps from entering
vanilla images; reuse compiled intermediates. Archive existing product ZIPs
outside product output first. Prior uploaded Drive fallbacks stay intact.
Verify actual images for no bundled Play Store/GMS, enabled blur defaults,
user properties, enforcing policy, partition size, mapper library and final
OTA integrity. Phone blur and recording testing remains separate.

Property access review found ro.custom.blur.enable had no exact label and
would fall back to default_prop. Label it surfaceflinger_prop (exact bool),
like the related SurfaceFlinger capability flags. Platform policy already
permits domain reads of this public configuration type. No broad default_prop
allow is added. Rebuild policy before finalizing both variants. Existing user
blur preferences remain respected; this sets the fresh-install default.

User subsequently requested both vanilla and GApps with blur, then removal
of all older spes deliverables locally and in the dedicated Drive folder.
Complete and verify both new OTAs before cleanup, keeping their checksum
sidecars and a cleanup report. No shared ROM product change is required: its
GMS override is conditional only on microG, which these builds exclude.

Reproducible selection uses TARGET_DISABLES_GMS ?= true in the device
product and TARGET_INCLUDE_MICROG=false. Vanilla entrypoint exports
TARGET_DISABLES_GMS=true, GApps exports false after rbe_auto and before lunch.
Both keep TARGET_USES_BLUR=true. Both scripts default to installclean when
switching flavor; SPES_INSTALLCLEAN=0 skips it for same-flavor policy retries.
The first vanilla pass completed APK compilation/preoptimization, then was
intentionally interrupted before OTA completion to include the property label.
The following incremental full build reuses that successful compilation.

## Verified pair, December 20

Vanilla final full otapackage completed at 10:11:18 UTC, 09:49 incremental
retry after initial app compilation and the blur-label review. GApps full
otapackage completed at 10:46:32 UTC, 34:22; RBE reported 4.72 GB down,
2208 cache hits. Logs spes-vanilla-user-build.log and
spes-gapps-user-build.log; final console logs in /tmp.

Both actual product images enable ro.custom.blur.enable=true and
ro.surface_flinger.supports_background_blur=1. Their system_ext policy
contexts label the blur default surfaceflinger_prop, exact bool. Both actual
vendor precompiled policies contain zero permissive domains. Both system
images report user, ro.secure=1 and ro.debuggable=0. Both keep the existing
60px RRO tuning and maintainer Chosumoru X Sehraan.

Vanilla target-files and product image contain no Play Store/GMS/microG.
GApps target-files and actual product image include Phonesky,
GoogleServicesFramework and PrebuiltGmsCoreVic with its modules, no microG.
Both actual vendor images contain current rebuilt 32/64-bit gralloccore.
Both ZIP integrity and payload boot/vendor_boot hash checks pass.
Physical device blur, recording and hardware functionality need retesting.
Existing user disable-window-blurs preference is respected; the property
sets the default for fresh installs. Repository test signing keys are used.

PenguinOS-spes-Android17-vanilla-user-blur-20261220.zip
1583418248 bytes
SHA256 4705a9accacf48158c88182ef2b7d6b1a334c9db257d077e0b96e490644583ca

PenguinOS-spes-Android17-GApps-user-blur-20261220.zip
2588060501 bytes
SHA256 ced387704fddda0bfb44f63ecb2ae6050a719409a0aff57202ff6673d19ad8f8

Local independent archives are stored in
/home/ubuntu/spes-build-archives/current-blur-20261220. No hard links to
mutable product output are used. Both source build entrypoints default to
installclean for flavor switches, retaining compiled intermediates.

## Verified public downloads

vanilla
https://drive.google.com/file/d/1qonCYC0MF_wlhBc1IrKc-lkR7Lu7j0cN/view

gapps
https://drive.google.com/file/d/1FKO67dzY5sZiMaRykaSfcQZNyuVj2Mj6/view

Both local SHA256 and Drive MD5 checks pass. Both links return HTTP 200
anonymously with the expected filename. Cleanup of older local/Drive spes
artifacts was explicitly authorized by the user and is recorded separately
in SPES_BLUR_CLEANUP_20261220.json. Keep both independent new OTA archives
and checksum sidecars. No device source or manifest was deleted.

Cleanup completed: 27 local archive/checksum files removed, 8 temporary
image/build folders removed, 14 older Drive files moved to Drive trash.
Logical removed size 24416329523 bytes (hard-linked copies may overcount
physical space). Drive folder contains exactly the two new OTA ZIPs and
their two SHA256 sidecars. Local new pair remains under
/home/ubuntu/spes-build-archives/current-blur-20261220. Sources, logs and
current compiled intermediates remain intact.
