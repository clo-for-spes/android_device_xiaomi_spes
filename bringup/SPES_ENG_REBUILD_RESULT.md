# Updated spes rebuild result

The reference-derived BPF cgroup-storage iteration fix is committed in kernel/xiaomi/sm6225 at 4fe873f57dbeddcd2ebc97c2129ac6375c7844a6. The final kernel validation rebuilt the patched object and completed successfully from that checked-out branch, producing Image.gz, DTBs, lcd.ko and tcp_bic.ko.

The full penguin_spes-cp2a-eng OTA was attempted with rbe_auto and Ninja. RBE initialized successfully and TARGET_BUILD_VARIANT was eng. Host bootstrap completed. Soong analysis then failed because the platform checkout is incomplete. Undefined modules include avf_build_flags_rust, rust_sysroot_defaults, llvm-build-host-tools-defaults and car-framework-aconfig-libraries. The corresponding required source repositories could not be restored from their pinned CLO revisions through the available endpoints. No missing-dependency bypass was enabled.

The initial source-configuration errors for Qualcomm core-utils, Qualcomm display and PGO profiles were resolved through targeted sync retries. The remaining failure is preserved in spes-eng-final-error.log and the accumulated log is spes-eng-build.log.

No updated boot image or OTA ZIP was produced. The standalone kernel archive does not include the new userspace networking fix and must not be presented as a complete boot-loop fix. Android compilation, VINTF/SELinux validation of the updated userspace image and on-device verification remain pending.

The boot-log evidence, compatibility decisions, local commits and patch files are preserved in the source bundle. The requested permissive mode is restricted to eng. Userdebug remains enforcing.
