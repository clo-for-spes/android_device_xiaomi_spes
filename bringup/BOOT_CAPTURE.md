# Persistent eng boot capture

Purpose: the previous normal-boot logs end at odsign key generation without a recorded reset. Recovery cannot mount encrypted userdata. Capture normal-boot diagnostics on unencrypted metadata so they can be recovered without mounting userdata.

Only penguin_spes eng installs this root diagnostic service and shell script. The existing requested permissive eng mode is preserved. Kernel command line log_buf_len=1M increases the runtime kernel ring from its 128 KiB default without changing kernel source or reserved pstore memory. No changes to odsign, key generation, encryption, hardware entropy, BPF checks or boot sequencing.

The service starts independently on early-init, waits up to 60 seconds for /metadata, requires at least 4 MiB free, creates /metadata/spes-boot-debug with root-only permissions, and records for up to 300 iterations with one-second sleeps. It stops earlier on sys.boot_completed. One logcat writer has 256 KiB rotation with two rotated files. One kernel snapshot is replaced every five iterations. Selected boot properties and relevant process/thread wait states are replaced every iteration. Snapshot files are fsynced. Existing encryption/signing key files are never opened. Only this recorder's known rotating output names are removed when a new normal boot starts.

The trace is timing instrumentation, not a boot fix. It consumes a few MiB of metadata and adds periodic I/O. It must be removed from production once the boot issue is understood. Read-only recovery access to metadata may replay its journal to recover committed logs. Do not format metadata.

Validation: shell parser, host_init_verifier and git diff --check pass. Complete OTA build succeeded as recorded below; phone test pending.

After flashing the diagnostic OTA, attempt normal boot with the USB cable connected. If it fails, enter recovery and run on the PC:

```bat
adb shell "grep -q ' /metadata ' /proc/mounts || mount -t ext4 -o ro /dev/block/by-name/metadata /metadata"
adb pull /metadata/spes-boot-debug spes-boot-debug
adb pull /sys/fs/pstore bootcapture-pstore
```

ZIP both output directories. The trace identifies its originating boot using boot-id.txt, fingerprint.txt and cmdline.txt. Recovery itself does not install/start this recorder, so entering recovery leaves the preceding normal-boot trace in place. Do not erase data or metadata. No boot success is claimed until tested on the phone.

## Build verification

Build exit 0 at 2026-12-17 20:59:48 UTC, elapsed 38:38, using rbe_auto and penguin_spes-cp2a-eng otapackage. RBE reports 199.85 MB downloaded and one cache hit. Host memory pressure slowed graph generation. No missing-dependency bypass was used.

Artifact out/target/product/spes/PenguinOS-spes-Android17-eng-bootcapture-20261217.zip, 1640658369 bytes. SHA256 `9ce468787e31f649a4f413e4f01db86729f49387a748062fa46265b8a3590a9f`. ZIP integrity passed. Both staged and target-file copies of the recorder match source, including logd readiness waiting. Packaged vendor_boot command line verified with printk.devkmsg=on, androidboot.selinux=permissive and log_buf_len=1M. Shell and host init verifier checks pass. Mocked-host execution verified missing-metadata and low-space guards, snapshot creation, unrelated-file preservation, logd readiness worker and boot-completion exit. These tests do not validate hardware behavior or prove boot success.

Source commits 65bbf46 and 94b9f77. Per-attempt build log spes-bootcapture-build.log. Diagnostic instrumentation is ready for a phone test; no fix to the unresolved signing/key-generation stage is claimed.

Verified Gofile upload https://gofile.io/d/LMhv8qFc
