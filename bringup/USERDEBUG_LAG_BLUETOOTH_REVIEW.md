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
