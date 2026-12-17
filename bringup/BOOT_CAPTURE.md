# Persistent eng boot capture

Purpose: the previous normal-boot logs end at odsign key generation without a recorded reset. Recovery cannot mount encrypted userdata. Capture normal-boot diagnostics on unencrypted metadata so they can be recovered without mounting userdata.

Only penguin_spes eng installs this root diagnostic service and shell script. The existing requested permissive eng mode is preserved. Kernel command line log_buf_len=1M increases the runtime kernel ring from its 128 KiB default without changing kernel source or reserved pstore memory. No changes to odsign, key generation, encryption, hardware entropy, BPF checks or boot sequencing.

The service starts independently on early-init, waits up to 60 seconds for /metadata, requires at least 4 MiB free, creates /metadata/spes-boot-debug with root-only permissions, and records for up to 300 iterations with one-second sleeps. It stops earlier on sys.boot_completed. One logcat writer has 256 KiB rotation with two rotated files. One kernel snapshot is replaced every five iterations. Selected boot properties and relevant process/thread wait states are replaced every iteration. Snapshot files are fsynced. Existing encryption/signing key files are never opened. Only this recorder's known rotating output names are removed when a new normal boot starts.

The trace is timing instrumentation, not a boot fix. It consumes a few MiB of metadata and adds periodic I/O. It must be removed from production once the boot issue is understood. Read-only recovery access to metadata may replay its journal to recover committed logs. Do not format metadata.

Validation: shell parser, host_init_verifier and git diff --check pass. Complete OTA build and phone test pending.

After flashing the diagnostic OTA, attempt normal boot with the USB cable connected. If it fails, enter recovery and run on the PC:

```bat
adb shell "grep -q ' /metadata ' /proc/mounts || mount -t ext4 -o ro /dev/block/by-name/metadata /metadata"
adb pull /metadata/spes-boot-debug spes-boot-debug
adb pull /sys/fs/pstore bootcapture-pstore
```

ZIP both output directories. The trace identifies its originating boot using boot-id.txt, fingerprint.txt and cmdline.txt. Recovery itself does not install/start this recorder, so entering recovery leaves the preceding normal-boot trace in place. Do not erase data or metadata. No boot success is claimed until tested on the phone.
