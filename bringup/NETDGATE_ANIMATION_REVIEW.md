# Netd passes, system_server fails on loopback telemetry

Evidence: /home/ubuntu/netdgate-{kernel,logcat,processes,properties}.txt.
Snapshot has apexd.status=ready, bpf.progs_loaded=1, netd=running,
netd1shot=stopped, SurfaceFlinger and zygote running, bootanim=running.
Logcat explicitly confirms libnetd_updatable_init success, so the preceding
netd version-gate fix passed this phone test.

## New fatal failure

system_server repeatedly SIGABRTs opening
/sys/fs/bpf/netd_shared/map_netd_loopback_access_ringbuf. The native
LoopbackEventHandler poller is started by ConnectivityService because the
real Android 17 platform enables loopback telemetry. However, the opted-in
4.19 networking program interface selects API 3600 (25Q2), below the loopback
feature's 3610 (25Q4) interface. Its kernel-gated map is deliberately absent.
The native local-network event collector is separate and is not the logged
abort in this capture. PermissionController DeadSystemException follows
system_server termination.

Connectivity commit a09a331e29 gates the JNI loopback telemetry startup only
when the explicit legacyRingbufOutput opt-in is active and the selected
program API is older than 25Q4. Normal devices retain existing startup and
failure checks. The local-network permission/event path remains enabled.

Loopback telemetry and newer cross-profile loopback enforcement are not
backported to the 4.19 legacy path: they depend on socket storage and newer
program variants. This delivery does not advertise a working implementation
of those features, invent events or use placeholder maps. Porting them would
require a separate reviewed kernel/program implementation. The new gate
avoids starting their collector against a program interface that lacks them.

## Ring-buffer mapped-page accounting defect

The kernel records 64 'BUG: Bad page map' warnings involving bpf-map VMAs,
with negative mapcounts including -509, -510 and -511. Stack traces show
unmap/exec/exit during system_server crashes. The imported ring-buffer
allocator uses GFP_KERNEL_ACCOUNT for pages subsequently mapped into userspace.
On this spes 4.19 tree CONFIG_MEMCG_KMEM is enabled, and __GFP_ACCOUNT sets
PageKmemcg by clearing PG_kmemcg (0x200) in page_type, a union with _mapcount.
vm_insert_page increments that same mapcount field. A fresh -1 mapcount
therefore starts at -513 after the kmem flag, reproducing the observed -509
after three mappings and page_mapcount's +1 adjustment.

The LG reference tree has newer memory-management backports and no PageKmemcg
page-type bit, so its accounted page-allocation policy cannot be copied here.
Kernel commit 8bd9c96a7 uses ordinary GFP_KERNEL for mapped ring-buffer pages.
The existing map.pages precharge and memlock accounting remain in place,
including physical pages and pointer-array/metadata allowance. Map lifetime,
restricted mmap permissions and helper validation remain unchanged.

The isolated host reproducer in tests/ringbuf_page_accounting.c uses the target
page-type and page_mapcount definitions. It reproduces -509 with kmem charging
and validates ordinary page accounting through 1-8 aliases plus modeled fork
and unmap. This is not execution of kernel mmap/poll on the phone. Integrated
kernel recompilation and full OTA packaging are in progress via rbe_auto.

The next phone test must install the full OTA for the JNI fix and run its
updated kernel for the allocation fix. Provide the payload-verified boot image
alongside the complete OTA because the prior installation retained an older
kernel. No data wipe, global kernel-version spoof or missing-dependency bypass.

## Related-consumer audit

Reviewed the three runtime Connectivity ring-buffer consumers together:

| Consumer | Legacy 4.19 result |
| --- | --- |
| LocalNetEventHandler | Its named map and copy-output program path are backported; retained. |
| LoopbackEventHandler | Producer requires the newer program/socket-storage interface; JNI startup is now gated to match the legacy program API. |
| NetworkTracePoller | Uses BpfRingbuf::Create returning a Result and already returns false on missing map; no fatal constructor and no speculative change. |

Reviewed BpfHandler cgroup attach/query hooks and NetworkStats iteration paths.
Newer socket-release/getsockopt/setsockopt hooks are guarded by actual kernel
version, and stats iteration has an explicit pre-5.10 fallback. No additional
confirmed fatal startup mismatch was found in these reviewed paths. Current
PermissionController failure follows DeadSystemException; fingerprint, GNSS
and DSP warnings remain hardware-validation work and are not identified as the
recorded system_server abort. This audit does not prove unseen boot stages or
hardware work correctly. Fatal startup stops later stages, so logs cannot
expose every future error in one pass.

## Complete build and packaging verification

Full OTA build exit 0 at 2026-12-18 16:17:44 UTC, duration 04:35, using
rbe_auto and penguin_spes-cp2a-eng otapackage. RBE reports 258.00 MB down,
57.35 MB up, 1 cache hit and 4 remote executions. Build log
spes-loopback-mmap-build.log. No ALLOW_MISSING_DEPENDENCIES.

OTA PenguinOS-spes-Android17-eng-loopback-mmapfix-20261218.zip,
1640665605 bytes, SHA256
6f1a062474cd13ed8bbd018e77e681ae6a24c2a84337bd1e32d46ddcf0464b36.
ZIP integrity passes. Extracted actual OTA boot partition is verified against
its manifest SHA256:
3a14ab7ab590e47d4821bc4e3207bd834c4307505a7c6778b7833b97202502ec.
Its kernel is byte-identical to the integrated product kernel, SHA256
e79e82e591c968de1a960ae3c6dfb6c4a9b73a31482a45e131130534c232d05b,
banner #3 SMP PREEMPT Fri Dec 18 16:13:40 UTC 2026.

Independently extracted the signed Tethering APEX and verified the updated
libservice-connectivity.so matches product output, SHA256
110a86abb1b371aec30170b24683bc181c455b8c53c08420192683b68bb1b2ec.
It contains the new explicit legacy-loopback telemetry diagnostic.

Boot delivery PenguinOS-spes-loopback-mmapfix-boot-20261218.zip,
37226517 bytes, SHA256
eb2b1d3a40372715b87b2340945f1cb8098fdd682066bcb3301e55d498a23d8e.
Contains the payload-verified boot.img, checksum and flashing instructions.
Install the full OTA, then explicitly flash the matching boot image to the
current slot and verify kernel #3. Android boot, real mmap/fork/exit behavior
and hardware operation still require a phone test.

## Verified rclone delivery

Uploaded both ZIPs and SHA256 sidecars to
 gdrive:miku_servers/PenguinOS-spes
using rclone. Remote MD5 values match both local ZIPs. Public Drive permissions
were enabled with rclone link, and unauthenticated Drive page requests succeed
with the exact expected filenames.

Full OTA: https://drive.google.com/file/d/1xA_12jDZ6D5iQmkYZboSehdGmvLOv9XK/view
Matching boot ZIP: https://drive.google.com/file/d/1yGRe2i9JjcEBWbd1sc9Oe5dWZkW-vBi9/view

After full OTA installation, extract boot.img from the matching ZIP and run
from bootloader fastboot:

    fastboot getvar current-slot
    fastboot flash boot boot.img
    fastboot reboot

The normal-boot adb shell uname -v must report kernel #3 from December 18
16:13:40. sys.boot_completed=1 and phone testing are required before claiming
boot success. If a later stage fails, collect a full adb bugreport (when its
services are available) alongside all-buffer logcat, dmesg, properties and
process state to batch independent failures without disabling fatal checks.
