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
