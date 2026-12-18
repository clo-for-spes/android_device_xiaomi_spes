# Ring-buffer port phone test

Evidence read from /home/ubuntu/ringbufport-debug.zip,
/home/ubuntu/ringbufport-pstore.zip and
/home/ubuntu/ringbufport-recovery-kernel.txt. Extracted evidence is under
boot-evidence-ringbufport in the build workspace.

## Confirmed failure

console-ramoops-0 reports at 6.356186 seconds:

    NetBpfLoad: libbpf: map 'local_net_note_op_ringbuf': failed to create: Invalid argument(-22)

Loading mainline/netd.o then fails. At 26.358632 seconds init explicitly
requests reboot,bpfloader-failed. At 27.706775 seconds the kernel restarts
with that command. Persistent logcat independently confirms bpfloader exits
with status 38 and its reboot_on_failure policy initiates shutdown.

This capture establishes a controlled BPF-loader failure, not a recorded
kernel panic or a watchdog reset. APEX activation and odsign complete in
the persistent state snapshot. The failure precedes verification/loading
of the new netd packet programs and native ring-buffer listener startup.

## Remaining uncertainty

EINVAL alone does not identify which BPF_MAP_CREATE validation failed.
The source checks cover unsupported map type, trailing syscall attributes,
NUMA, ring-buffer flags/key/value/size, map name and BTF metadata.
The declared ring-buffer size is 4096 bytes, with zero key/value sizes and
flags; those declarations alone do not establish the actual syscall
attributes on the phone. No additional detailed map-creation diagnostics
are present in these logs.

The old kernel banner timestamp is not sufficient proof that an old
kernel was flashed. Compare installed boot hashes or add an explicit port
marker when testing this hypothesis. Do not claim a specific rejected
attribute, disable critical loading, or revert permission enforcement
without further evidence. The next diagnostic should print actual map
creation attributes and identify the kernel rejection branch.

No runtime source changes or new OTA were made as part of this log review.

## Resolved kernel mismatch after direct payload inspection

The earlier timestamp caveat above was too conservative. Directly decompressed
kernels establish different build banners:

- Running phone kernel, present in both debug/kernel.txt and console-ramoops-0:
  `#1 SMP PREEMPT Thu Dec 17 12:05:42 UTC 2026`.
- Actual boot partition extracted from the uploaded ringbufport OTA payload:
  `#2 SMP PREEMPT Fri Dec 18 09:39:03 UTC 2026`.

The older banner exactly matches the retained pre-port kernel at
/tmp/spes-eng-boot-verification/kernel (SHA256
94f407ac4bc5b69e648c52deed69c1904ad9167f51ae8b5f60d6f81531af25a5).
The actual OTA kernel SHA256 is
4deb1e49c479b1efdb5d40c1951efcd8944ea14ed1f91c22ce7d36e851680d96.
The integrated ELF registers slot 27 in bpf_map_types to ringbuf_map_ops.
A host build of the same libbpf parses the actual packaged netd.o ring buffer
as type 27, key/value zero, max_entries 4096, flags zero, BTF IDs zero.
Host privileged syscall execution was unavailable, so no successful kernel
runtime map creation is claimed from that test.

The captured phone boot did not run the new ring-buffer kernel. Its rejection
of the new map therefore does not establish a defect in the port allocator.
The exact reason the older kernel remained active (slot, flash selection or
installation behavior) is not established by these captures.

Extracted boot.img directly from the full OTA payload, applied its compressed
replacement operations, verified operation hashes and the manifest partition
hash, then unpacked and checked its kernel. Boot partition SHA256 is
44b8ec612fcc24cbabf287ea1176e9b6ad74f43360982b2d1118714c64308e20.
It matches the target-files IMAGES/boot.img. The loose product boot.img has
a different full-image hash after ramdisk packaging, but the kernel is identical.

Deliver the verified OTA boot image for direct flashing to the current slot.
This corrects the demonstrated kernel/userspace mismatch without speculative
ABI source changes. The complete OTA already built successfully using rbe_auto;
no new compilation is required for this delivery correction. Android boot and
on-device ring-buffer verifier/mmap/poll remain unverified until the phone test.

Download https://sendit.sh/8m628/XcNmZ.zip
Archive PenguinOS-spes-ringbufport-boot-fix-20261218.zip, 37226414 bytes,
SHA256 9a719c77571f92154ceb508cf11974dc7310d90868cacb02eb83ce2d60a6d09f.
Extract boot.img, check its SHA256, then run:

    fastboot getvar current-slot
    fastboot flash boot boot.img
    fastboot reboot

These commands target the current slot; they do not assume slot a or b.
