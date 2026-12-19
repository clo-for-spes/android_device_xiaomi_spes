# December 19: lag and Bluetooth binding failures

Evidence read together: /home/ubuntu/new-avc_denied.txt,
/home/ubuntu/new-booted_log2.txt and /home/ubuntu/new-crash.txt.
New boot log has 200449 lines, including 112137 ZygoteProcess connection
warnings. Chrome native-only sandbox app-zygote processes repeatedly abort,
then system_server's process-start handler spends repeated long intervals
retrying their refused abstract sockets. BluetoothManagerService repeatedly
binds AdapterService and times out after four seconds; the log contains no
successful Bluetooth process startup in these captures. This supports process
startup blockage as a cause of Bluetooth unavailability, but does not establish
that radio/firmware functionality will pass once the process can start.

## Native-zygote compatibility defect

system/zygote child_process.rs iterates all CapabilityFlags known to current
userspace and calls cap_within_bound(...).expect(...). These include capability
numbers 38,39,40 introduced after the device kernel. The actual spes kernel
sets CAP_LAST_CAP=CAP_AUDIT_READ=37. Its PR_CAPBSET_READ implementation explicitly
returns EINVAL when the requested capability exceeds that value. The existing
native loop therefore aborts when it reaches the first unsupported capability.
The Java zygote already terminates its capability loop at the running kernel
limit. This is a demonstrable native-zygote bug consistent with the captured
zygote-child SIGABRT and connection timeouts. These logs lack a complete panic
tombstone, so another specialization failure cannot be ruled out until retest.

System/zygote commit ec5895e limits the loop using libcap cap_max_bits(), which
is initialized by probing the actual kernel in libcap's constructor. Supported
capability checks and drops retain their original fatal error handling. No
capability is newly granted and no sandbox or SELinux check is bypassed.
A Rust host regression harness using the actual modified loop and mocked
capability backend passes 38/41 capability counts and empty/partial/full
retained sets. This verifies selection and dropping, not on-phone execution.
Shared runtime source is necessary because device configuration cannot fix
this loop. Kernel-version spoofing and suppression of retries are not used.

## Observed denials

SystemUI reads Bluetooth LE audio configuration properties but is denied
bluetooth_lea_prop file read. Allow read-only property access from its platform
app domain. Its FPS overlay also reads vendor_sysfs_graphics measured_fps;
allow read-only graphics status through the existing device app role.
The full log also shows vendor_hal_usb_qti denied search of sysfs_udc:dir;
allow that directory traversal. Commit device e4e3d86. Global enforcing remains.
These property denials alone do not explain AdapterService never starting.

## Userdebug conversion

Use build-spes-userdebug.sh, which sources rbe_auto, lunches
penguin_spes-cp2a-userdebug and builds the complete otapackage. No missing
 dependency flag. Userdebug retains debuggability with optimized release-like
runtime rather than eng overhead. The device's existing eng-only boot recorder
and kernel printk diagnostics are omitted. Persistent early-boot debug data
from previous images is not treated as current evidence.

The earlier fingerprint/Qualcomm location crash storms are absent from the
new supplied crash buffer. The new recurring abort is zygote-child. PowerHAL
still logs unsupported cpu-llcc-ddr resource requests (~598 occurrences),
while the kernel has cpu-cpu-ddr bandwidth hardware. Target config already
marks the LLCC class unsupported. No guessed bandwidth-unit remapping,
overclock, or thermal bypass is applied. Fixing process startup and eliminating
eng overhead are the evidence-based changes in this pass. Battery authentication
retry logs and some jank warnings remain; their performance impact requires
live CPU/thread tracing after process startup is corrected.

Full userdebug build and fresh hardware test are pending. Do not claim lag
or Bluetooth resolved solely from compilation.

Validation harness retained in bringup/validation/native_zygote_capability_bounds.rs. libcap initialization was checked in external/libcap/libcap/cap_alloc.c: constructor probes PR_CAPBSET_READ boundaries before cap_max_bits() is used. Bluetooth has nine TIMEOUT_BIND messages; the observed SystemUI LE-audio property access denial is addressed independently, without claiming it causes radio startup failure.

## Complete userdebug build and image verification

Build exit 0 at 2026-12-19 06:47:09 UTC, duration 43:18, using rbe_auto
and penguin_spes-cp2a-userdebug otapackage. RBE reports 39.29 GB down,
28.98 GB up, 54606 remote executions and 30 local fallbacks.
Build log: spes-userdebug-zygote-btfix-build.log.
Build entrypoint is committed at bringup/build-userdebug.sh (78bc18d).
No ALLOW_MISSING_DEPENDENCIES, policy-check bypass or permissive override.
The variant switch caused a normal build-output installclean; no phone data
was modified by that host operation.

Neverallow and full build checks pass. Actual product build.prop reports
ro.build.type=userdebug, ro.secure=1, ro.debuggable=1. The userdebug product
omits the eng-only boot recorder. The actual payload vendor_boot command line
has no permissive override, printk.devkmsg=on or log_buf_len=1M.
The platform's existing su and Qualcomm diagnostic permissive domains remain;
normal framework, Bluetooth and fingerprint/camera domains are not permissive.

The actual system filesystem image was opened read-only and both zygote_next
and its libzygote.dylib.so extracted. They match the newly compiled product
outputs. The library defines child_process::re_initialize and imports the
runtime cap_max_bits function. SHA256 of the image library:
195b34811219224056f6ea20ec86b894446ee91547c0b194a0a767b29cbbbf5e.
Image executable SHA256:
24d84a355d6af10931e97f602ff1c73edf6f8fb8402431b66ef4ae755b171375.

OTA: PenguinOS-spes-Android17-userdebug-zygote-btfix-20261219.zip,
1593974462 bytes, SHA256
53b0fb7348ff454760456464143f498d6d9471cbef5a72e7d7ad1f669a259313.
ZIP integrity passes. Both boot partitions were extracted from the actual
signed OTA payload and verified against operation hashes and manifest hashes.
boot.img (134217728 bytes) SHA256
56f9ef625a01135c37b75c13a3cdea76049b416610cb94ef46e68416dd69f9f2.
vendor_boot.img (100663296 bytes) SHA256
afd5fa7f238ae12d8c3eadbd4e10e4a1d7cf1b96129ddaf6cfede42ff5621488.
Both match the final target-files images.

Matching image ZIP: PenguinOS-spes-userdebug-images-20261219.zip,
41470819 bytes, SHA256
9122e5fc469bee801f758ffe5dd8c994e9a40b34580892a13062917ece6aea51.
Archive CRC and exact entries verified: boot.img, vendor_boot.img,
SHA256SUMS.txt and FLASH.txt. Install the full OTA, then explicitly flash both
matching images from bootloader fastboot to avoid retaining the previous
variant's boot or vendor boot. Keep userdata intact. On-phone verification
must check userdebug/Enforcing/boot completion and test Chrome native sandbox
startup, app switching and Bluetooth enabling/pairing/audio. Runtime results
remain pending; compilation cannot establish that every lag/BT issue is fixed.

## Verified public delivery

Uploaded using rclone to gdrive:miku_servers/PenguinOS-spes. Both remote MD5
checksums match the local ZIPs. SHA256 sidecars accompany both downloads.
rclone link enabled public access and unauthenticated requests verified each
Drive page returns the exact intended filename.
OTA: https://drive.google.com/file/d/1mhbPv81l-LUMshue1SyA5XxZfkEKDKsy/view
Images: https://drive.google.com/file/d/1nVcIt2lcN5VFpityv_eR9trwpmdQwsKx/view

After full OTA installation, extract the matching small ZIP and run:

    fastboot getvar current-slot
    fastboot flash boot boot.img
    fastboot flash vendor_boot vendor_boot.img
    fastboot reboot

Then verify ro.build.type=userdebug, getenforce=Enforcing and
sys.boot_completed=1. Test Chrome rendering/app switching before retesting
Bluetooth service enabling, pairing and audio. No data wipe is requested.
If problems remain, collect adb bugreport plus full logcat, dmesg, properties
and process state from this image; fresh runtime evidence is needed to
identify any remaining controller or UI scheduling issue.
