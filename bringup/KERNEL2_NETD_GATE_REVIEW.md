# Corrected-kernel phone boot: netd initialization gate

Evidence: /home/ubuntu/after-kernel2-pstore.zip and
/home/ubuntu/after-kernel2-recovery-kernel.txt. No new debug ZIP was present.
Extracted console and decoded pmsg are under boot-evidence-kernel2.
User-provided SHA256 for boot_a and boot_b both match the verified OTA image:
44b8ec612fcc24cbabf287ea1176e9b6ad74f43360982b2d1118714c64308e20.

## Phone result

The normal-boot console confirms #2 SMP PREEMPT Fri Dec 18 09:39:03 UTC 2026.
NetBpfLoad transfers to uprobestatsbpfload at 7.240739 seconds, then reports
success at 7.326858. bpfloader exits status 0. The ring-buffer map and the
selected netd programs now load on the phone. Optional uprobe/memory tracing
objects still fail on this older kernel but are not the recorded reset cause.

netd1shot starts at 7.328408 seconds. pmsg records:

    libnetd_updatable_init: Failed: 25Q2+ platform with kernel version < 5.4.0 is unsupported

The native process aborts in libnetd_updatable_init. At 7.427897 seconds init
initiates reboot,netd1shot-fail; the kernel restarts at 8.924149 seconds.
The apexd/vold failure messages during shutdown follow the first reboot
request and are not the initial trigger in this capture.

## Source fix

Connectivity commit e67a5c0a09 aligns BpfHandler::initPrograms with
NetBpfLoad's existing explicit legacyRingbufOutput opt-in. It requires both
ro.bpf.legacy_kernel=true and ro.bpf.ringbuf_output=true and actual kernel
>=4.19,<5.4. Other devices retain the original 5.4 gate. Actual uname stays
unchanged. All subsequent map/program accessibility, cgroup attachments and
queries, map reads, memlock and networking checks remain in place. Abort and
reboot_on_failure remain active for genuine initialization failures.

This is a shared Connectivity source fix because a device makefile cannot
change libnetd_updatable's native startup check. No generic minimum-kernel
spoofing or missing dependency setting is used. Full OTA build via rbe_auto
started at 2026-12-18 15:30:21 UTC; completion pending. Actual successful
netd startup and Android boot still require a new phone test.

## Complete OTA build result

Build exit 0 at 2026-12-18 15:37:59 UTC, duration 07:31, using
build-spes-eng.sh (sources rbe_auto) and penguin_spes-cp2a-eng otapackage.
RBE: 313.32 MB downloaded, 59.36 MB uploaded, 1 cache hit,
127 remote executions and 18 local fallbacks. No ALLOW_MISSING_DEPENDENCIES.
Build log: spes-netdgate-build.log.

Artifact: out/target/product/spes/PenguinOS-spes-Android17-eng-netdgatefix-20261218.zip
Size: 1640665993 bytes.
SHA256: d8cfdc03cec11c9eeb6a2188d5cf0fcd742630a29e6829f863f42ce7cfb1ad7b.
ZIP integrity passes. The actual OTA payload boot partition was extracted
and verified against its manifest hash; it remains
44b8ec612fcc24cbabf287ea1176e9b6ad74f43360982b2d1118714c64308e20,
matching both boot partitions already flashed on the phone.

The signed compressed Tethering APEX was independently decompressed and
extracted. Its lib64/libnetd_updatable.so matches the rebuilt product library:
SHA256 e1e7df74a97356e8544ff55968cf757e3fef362d1a78c7b11fd0c604ccc46f48,
Build ID 18a055fc53d7ba643737fc78bdae4ff5. It differs from the aborting phone
library Build ID 88dad6f6453ab834d51fff0cebb31d57. The target-files SYSTEM
APEX is byte-identical to the verified product APEX.

Install this complete OTA to apply the native Tethering APEX fix. A boot-only
flash cannot update that library. Successful netd startup, ring-buffer listener
initialization and full Android boot remain pending the next phone test.

Sendit full OTA mirror: https://sendit.sh/ycxhM/12uiE.zip (1640665993 bytes reported by upload). Google Drive upload via the configured gdrive rclone remote is in progress at user request.

## Google Drive delivery

Uploaded via the configured gdrive rclone remote to
miku_servers/PenguinOS-spes/PenguinOS-spes-Android17-eng-netdgatefix-20261218.zip.
Remote MD5 94174dbec02b9a765a361023365e8b1e matches the local ZIP.
rclone link enabled public access. An unauthenticated request to the public
Drive page succeeds and returns the exact artifact filename in its title.
Public link: https://drive.google.com/file/d/11UKopqokYS0kPnxcLwAEvMMVM96TVoGu/view
A SHA256 sidecar is stored beside the OTA on Drive.
