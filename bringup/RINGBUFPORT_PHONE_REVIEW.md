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
