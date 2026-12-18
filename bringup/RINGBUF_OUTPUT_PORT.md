# 4.19 local-network ring-buffer port

## Confirmed blocker

The netmapsfix phone test repeatedly aborts system_server in LocalNetEventHandler::GetRingbuf because /sys/fs/bpf/netd_shared/map_netd_local_net_note_op_ringbuf does not exist. The loader excluded that map at its upstream 5.10 gate, while Android 17's enabled local-network permission event reader requires it. Eager-reader suppression alone would not implement the enabled feature.

## Chosen implementation

Backport the ring-buffer map ABI, mmap/poll interfaces and copy-output/query helpers into the existing 4.19 spes kernel. Starting implementation is kernel/bpf/ringbuf.c from the user-referenced LG source checkout, pinned at 20e4dd6bf3e6c61fee81ad3bdbc9b813ffada4c9. Adapt map operations to the older kernel, remove unsupported BTF map metadata hooks, account physical pages/page-pointer storage against the existing memlock mechanism, require CAP_SYS_ADMIN for allocation, and drain queued irq_work before freeing. Generic map mmap permits shared mappings only, excludes execution and checks writable-file access; ring-specific mmap limits writable mappings to the consumer page. VMA file references retain map lifetime. Producer/data mappings cannot be made writable. Preserve upstream map ID 27 and helper IDs 130/134. Reserve/submit/discard helper IDs are reserved in UAPI but not exposed to BPF programs; they require newer verifier allocation tracking and are deliberately not claimed as supported. Verifier checks restrict copy-output/query to ring-buffer maps and ring-buffer maps to these helpers.

Connectivity adds explicit ingress/egress 4.19 variants for the 25Q2 local-network permission logic. They use the real 4.19 compile-time feature level, uncached LPM lookups, and copy an initialized UID/PID event to the ring via helper 130. PID is zero because the cgroup skb path does not provide a reliable originating process ID; do not fabricate one. Per-minute event cache advances only when output succeeds, so a full buffer does not suppress later retries. Existing permission decisions are retained, not replaced with allow-all.

Device opt-in ro.bpf.ringbuf_output=true selects API 3600 program variants only alongside ro.bpf.legacy_kernel=true and an actual 4.19<=kernel<5.4. Both map loader implementations permit only the named local_net_note_op_ringbuf to use the copy-output backport; all other ring buffers and socket storage retain original requirements. The legacy 25Q2 loader startup check recognizes this explicit capability; all actual program/map loading failures remain enforced. Userspace maps continue to use actual platform API. No kernel-version spoofing, fake completion properties, Java/native abort suppression, signing bypass or encryption change.

This is a targeted local-network path, not a complete implementation of every Android 17 BPF feature. Newer loopback/socket-storage telemetry paths, optional BPF programs and other device hardware remain separate validation items. Permission and networking behavior must be verified on the phone before claiming production readiness.

## Validation before full OTA

- Final full standalone kernel compile succeeded via validate-spes-kernel.sh, which invokes rbe_auto, producing Image.gz, DTBs and both configured modules. Log spes-ringbuf-kernel-final.log.
- Kernel UAPI IDs checked against upstream stable values, including map type 27, output helper 130 and query helper 134. Actual uname is unchanged.
- Host harness uses the actual kernel reserve/commit routines with host substitutes for kernel primitives and double-mapped pages. It passes 10000 wrap/consume iterations, discard, full-buffer, wakeup flags, oversized requests and pending-record overwrite protection. This is not execution of kernel mmap/poll on the phone.
- Host harness executes the actual local-network permission/reporting function with mocked map/helper inputs. Sixteen cases cover allow/deny, notes enabled/disabled, full output handling and event-cache behavior. No reserve helper is called on 4.19.
- New generated BPF ingress/egress sections are 703/714 instruction slots, below 4096, with acyclic reachable CFG and no JMP32. Calls are IDs 1,2,46,47,68,125,130; none use socket storage or reserve/submit/discard.
- git diff --check passes for all three changed repositories.

Full OTA compilation and packaged-binary checks succeeded as recorded below; on-device mmap/poll/verifier/permission testing remains pending. Persistent boot diagnostics remain enabled for that phone test.

## Complete OTA result

Build exit 0 at 2026-12-18 09:43:18 UTC, duration 11:45, using rbe_auto and penguin_spes-cp2a-eng otapackage. RBE reports 413.34 MB downloaded, 422.06 MB uploaded, one cache hit and 150 remote executions. Updated Tethering APEX packaging checks passed. ZIP integrity passed. No ALLOW_MISSING_DEPENDENCIES used.

Artifact out/target/product/spes/PenguinOS-spes-Android17-eng-ringbufport-20261218.zip, 1640665081 bytes. SHA256 `ab1f4aef44bb3fbdf32984d257ffbbeb7b805935afe2bc3e2599586baac4091c`. Build log spes-ringbufport-build.log.

Unpacked actual boot.img kernel matches the integrated source-build Image.gz exactly, SHA256 4deb1e49c479b1efdb5d40c1951efcd8944ea14ed1f91c22ce7d36e851680d96. Integrated System.map contains ringbuf_map_ops, bpf_ringbuf_output and bpf_ringbuf_query plus their prototypes. Both kernel modules were refreshed. Packaged system property ro.bpf.ringbuf_output=true is present, and target-file Tethering APEX matches installed output. Actual OTA BPF sections, independently from standalone objects, are 703/714 slots, acyclic, no JMP32, helpers 1/2/46/47/68/125/130 only.

Additional host test of actual ring-specific mmap callback verifies consumer-only writable mapping and removal of VM_MAYWRITE from read-only producer/data mappings. This does not substitute for on-device mmap/poll. Validation harness sources archived at spes-ringbuf-validation-sources.tar.gz.

Local source commits kernel c85d62f54, Connectivity e36dfd3786, device d7fe954. No upstream push. Diagnostic eng remains permissive as requested. No device boot success, complete Android 17 policy coverage or hardware stability is claimed yet.

Verified matching-checksum Filebin upload https://filebin.net/zsloww733xfb17gg/PenguinOS-spes-Android17-eng-ringbufport-20261218.zip
