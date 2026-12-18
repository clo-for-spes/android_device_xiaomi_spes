# December 18 persistent boot trace: confirmed BPF reboot

Inputs are /home/ubuntu/console-ramoops-0, /home/ubuntu/pmsg-ramoops-0 and /home/ubuntu/spes-boot-debug.zip. Older workspace-root pstore files dated December 17 are not used. Extracted under boot-evidence-dec18. Recorder fingerprint timestamp 1797538870 identifies the boot-capture OTA.

## Confirmed behavior

The recorder works. Its saved state at uptime 13.62 seconds has apexd.status=ready, odsign.key.done=1, odsign.verification.done=1 and init.svc.odsign=stopped. /dev/hw_random exists with the expected seeder ownership. PRNG main thread is waiting in epoll, consistent with its serving loop after successful setup, rather than the setup-failure thread park.

Signing is not the cause of this captured reboot: init's odsign.key.done wait completes in 713ms. All APEX and signing completion properties are satisfied before the fatal BPF action.

At 13.684216 seconds netbpfload reports actual kernel 4.19.325 with the previously configured legacy API path and transfers control onward. UprobeStats reports optional unsupported programs, but transfers to the Rust system BPF loader. Noncritical libbpf programs report missing BTF, FUSE program type and unsupported maps.

At 13.770206 seconds BpfLoader-rs panics while loading /system/etc/bpf/bpfRingbufProg.bpf. Its test_ringbuf map creation returns EINVAL. The process receives SIGABRT, and init's existing reboot_on_failure policy requests reboot,bpfloader-failed at 13.814390 seconds. The kernel executes that reboot at 15.626397 seconds. This is an explicit userspace-triggered reboot, not an inferred watchdog or TEE reset.

## Root cause and fix

system/bpf/progs/bpfRingbufProg.c declares the socket test program with DEFINE_BPF_PROG_KVER KVER(5,10,0). The Rust descriptor lists it as critical for debug builds but loses that minimum version, so it attempts creating an unsupported ring-buffer map on Linux 4.19 before applying any valid whole-object gate.

Add a minimum-kernel field to BpfFileDesc with default zero and apply 5.10 only to the ring-buffer test object, matching its original C metadata. Check this minimum before opening/loading the object through libbpf. Keep critical=true and the existing panic/reboot behavior for supported kernels. Other BPF objects and networking loads remain subject to their existing checks. No kernel-version spoofing or bpf.progs_loaded override is introduced.

This shared system/bpf fix is necessary because the debug test is required by bpfloader's module definition and the device tree cannot correctly repair the loader's missing object-version semantics. Removing the object from the product would instead leave a required critical file missing.

## Validation

Three host Rust regression checks use extracted production descriptors, gate code and panic caller with mocked kernel versions/libbpf failures. They pass for skipping the test before libbpf on 4.19/5.4/5.9, retaining fatal failure on 5.10/6.1, and continuing to load unrelated objects on 4.19. The test's 5.10 minimum is cross-checked against the C source. These checks do not execute BPF on the phone. Full Android rebuild succeeded as recorded below; next phone boot pending. The optional BPF and sensors errors are not claimed fixed. Existing persistent diagnostics remain available in the next build.

## Complete OTA verification

Full penguin_spes-cp2a-eng otapackage build succeeded using rbe_auto at 2026-12-18 05:23:39 UTC, exit 0, duration 04:53. RBE reports one remote execution, 199.85 MB downloaded and 199.60 MB uploaded. Rust compiler and Clippy completed successfully. Target-files SYSTEM/bin/bpfloader matches the newly compiled binary and contains the minimum-kernel skip diagnostic. ZIP integrity check passed.

Artifact out/target/product/spes/PenguinOS-spes-Android17-eng-bpffix-20261218.zip, 1640666485 bytes. SHA256 `3bd5f797d8472d57c3b8c274c9bcc9aff5123c7bc8b312029d938aea9034168c`. Build log spes-bpffix-build.log. Shared fix system/bpf commit b72928b, branch spes-bpf-kernel-gates. All fixes committed locally; no upstream push. No on-device boot success is claimed yet.

The separate supplied pmsg file decoded into 6247 complete records without skipped bytes and independently confirms the BPF loader SIGABRT.

Verified matching-size Gofile upload https://gofile.io/d/HigyZzMF
