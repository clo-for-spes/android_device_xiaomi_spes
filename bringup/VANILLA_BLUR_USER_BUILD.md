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
