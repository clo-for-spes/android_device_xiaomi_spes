# Successful complete eng OTA build

The complete penguin_spes-cp2a-eng OTA build exited 0 on 2026-12-17 at 12:42:40 UTC after 1 hour 53 minutes 40 seconds. rbe_auto was enabled. The final run recorded 106876 remote executions, 279 local fallbacks, 46.69 GB downloaded and 26.08 GB uploaded.

The final artifact is out/target/product/spes/PenguinOS-spes-Android17-eng-permissive-20261217.zip. It is 1640679453 bytes with SHA-256 9203145104dfaa5d60ee6b14d03d594b762f393555dfd96325c27589f93b6545. The original build output penguin_spes-ota.zip has identical bytes. ZIP integrity, OTA VINTF and policy compilation passed. Missing-dependency checks remained enabled.

OTA metadata declares Android 17, SDK 37, eng, AB OTA, spes and spesn, and development test keys. The packaged vendor_boot image was unpacked and its command line contains androidboot.selinux=permissive. The extracted boot kernel matches the staged integrated kernel. The staged networking APEX loader contains the explicit legacy-kernel path and the system build properties enable ro.bpf.legacy_kernel=true. The early-init executable label is installed. lcd.ko and tcp_bic.ko are staged under system/lib/modules.

The candidate boot fixes include the real-kernel legacy networking path, the early-init SELinux label, and the reference-derived BPF cgroup-storage end-of-list fix. Physical boot, mobile data, Wi-Fi, VPN, tethering, camera, encryption, NFC and installation have not been tested with this new image. Gatekeeper and Keymaster ownership aborts from the supplied logs still require on-device verification after the immediate boot-loop fix.

Required unavailable CLO platform snapshots were replaced with pinned clean local Android 17/26Q2 revisions through .repo/local_manifests/spes-build-fallbacks.xml. The base manifest remains unchanged. PLATFORM_FALLBACKS.md lists exact replacements. These platform substitutions extend beyond device-specific sources and require device validation. They allowed the full build to complete. Older blocker notes describe prior attempts and are superseded by this result.

Logs and checks are spes-eng-build.log, the .sha256 sidecar and SPES_ENG_REBUILD_RESULT.json.
