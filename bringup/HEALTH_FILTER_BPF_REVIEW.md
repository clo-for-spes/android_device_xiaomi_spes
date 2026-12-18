# BPF-fix retry: critical healthd filter rejected

Inputs /home/ubuntu/new-after-bpffix-recovery-kernel.txt, /home/ubuntu/new-bpffix-retry-debug.zip and /home/ubuntu/new-bpffix-retry-pstore.zip. Extracted under boot-evidence-bpffix-retry. Pmsg decodes 13085 complete records without skipped/trailing bytes.

## Confirmed cause

The previous fix works: pmsg explicitly logs Skip loading /system/etc/bpf/bpfRingbufProg.bpf: kernel 4130145 is older than required 50a0000. Rust BPF loading continues to the legacy vendor loader rather than panicking on the test. APEX and odsign completion properties are satisfied.

At 6.431007 seconds the vendor loader tries /vendor/etc/bpf/filterPowerSupplyEvents.o, critical for healthd. BPF_PROG_LOAD returns EINVAL, with verifier message back-edge from insn 7 to 8. It logs CRITICAL FAILURE LOADING BPF PROGRAMS FROM /vendor/etc/bpf, delays 20 seconds on its existing failure path, exits unsuccessfully and triggers reboot,bpfloader-failed at 26.432771 seconds. Kernel executes the reboot at 27.975478 seconds. This is the next explicit software reboot cause.

Recovery dmesg now retains early PMIC messages. It reports Hard Reset/cold boot and PS_HOLD/MSM Controlled Shutdown. Those hardware register summaries are consistent with a controlled reset, while the preceding normal-boot trace independently identifies the loader failure. They do not require a separate inferred watchdog diagnosis.

## Source and correction

hardware/interfaces/health/utils/libhealthloop/filterPowerSupplyEvents.c scans offsets 32 through 255 for SUBSYSTEM=, with source comments requiring loop unrolling. Generated BPF contained a bounded loop, which the 4.19 verifier rejects. Force full unrolling. A directive alone produces 4276 instruction slots and would exceed the legacy 4096-instruction maximum, so also initialize the 16-byte scratch buffer once before the loop. Each scan helper writes exactly 11 bytes; the remaining bytes retain their initial zero padding. The longer 13-byte read only occurs on a path that always returns, so it cannot affect a later scan. Keep the full 256-byte scan bound and accept/drop behavior.

This changes only C code in the shared health filter. A device-only packaging replacement would need duplicate required-module overrides; the small shared source correction instead enforces the original unrolling intent. Keep the filter's CRITICAL(healthd) declaration, normal attachment and loader failure behavior. No health filtering, BPF checks, signing or encryption is disabled.

## Validation

Standalone BPF compilation with matching compiler/include/optimization flags produces 3607 instruction slots. An instruction-level control-flow audit finds no reachable cycles and no JMP32 instructions. Native execution of original and corrected C with a mocked skb-load helper matches on 24665 cases covering all scan offsets, truncated packets, non-power-supply fields and randomized inputs. These checks do not substitute for the phone's verifier. Full OTA build and packaged-object audit pending. Persistent diagnostics remain enabled for the next test.
