# After-flash boot evidence review

Inputs are /home/ubuntu/after-flash-pstore.zip and /home/ubuntu/after-flash-recovery.log.
The ZIP contains one console log and no pmsg log. The supplied boot_b and vendor_boot_b hashes match the December 17 complete eng OTA.

## Confirmed observations

- First-stage init starts at 2.237836 seconds and switches into /first_stage_ramdisk.
- Metadata mounts successfully. Its unclean-shutdown journal is recovered.
- dm-0 mounts at 2.276130 seconds. The log does not identify the cause of the subsequent fatal path.
- At 2.443331 seconds the kernel reboots with the literal target `reboot_target=recovery`.
- There is no captured kernel panic, second-stage init, APEX startup or sscrpcd startup in this attempt.
- Recovery log is from the recovery session used to collect evidence, not a recorded fatal error from the failed normal boot.

## Confirmed source defects and changes

system/core/init/reboot_utils.cpp advances past a command-line key using sizeof(std::string)-1 rather than the key's length. On this build that leaves `reboot_target=recovery`, reproducing the exact malformed target in pstore. Replace it with string.size(). This shared init fix is necessary because device configuration cannot repair the parser. It corrects fatal recovery routing but is not evidence that the underlying first-stage failure is repaired.

The 4.19 kernel defaults to ten /dev/kmsg messages per five-second interval per open file. Exactly ten init messages are captured here. Enable printk.devkmsg=on for spes eng builds to preserve subsequent fatal diagnostics. This is diagnostic only, not a mount or hardware workaround.

## Unresolved

The original first-stage fatal condition is not recorded. Do not attribute it to sensors, apexd, SELinux, userdata corruption or AVB without further evidence. Do not wipe data or metadata. The command line also contains both the device qcom fstab suffix and a bootloader-supplied default suffix. Neither its presence alone nor the successful metadata/system mount proves it is the cause.

## Validation

Source diff whitespace checks pass. Complete OTA rebuild succeeded as recorded below. On-device validation remains pending.

## Rebuild result

Complete penguin_spes-cp2a-eng otapackage build succeeded using rbe_auto at 2026-12-17 18:46:23 UTC, exit 0, duration 11:57. VINTF reported COMPATIBLE. Packaged vendor_boot command line includes androidboot.selinux=permissive and printk.devkmsg=on. Both init stages and recovery ramdisk rebuilt successfully.

OTA is out/target/product/spes/PenguinOS-spes-Android17-eng-initdiag-20261217.zip, 1640679153 bytes. Original input artifacts are retained. RBE recorded 123 cache hits, 5 remote executions and 18 local fallbacks. Source commits are system/core 0bc5bbaf3 and device/xiaomi/spes 11287c2. Device boot remains unverified and the original first-stage fatal condition requires a new unrestricted pstore capture.

SHA256 `90eb3d28ccdf123ad6fd52f9f333e93d83831b85fb9683308306c770e02872fa`.
