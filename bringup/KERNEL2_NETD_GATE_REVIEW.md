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
