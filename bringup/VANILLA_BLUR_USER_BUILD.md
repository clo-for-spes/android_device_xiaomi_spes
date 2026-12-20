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
