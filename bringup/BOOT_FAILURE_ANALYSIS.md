# spes boot failure investigation

The supplied console comes from Linux 4.19.325-vauxite built on 2026-12-15. The kernel reaches Android init, mounts data and activates the networking APEX. This is a userspace-triggered reboot, with no kernel panic visible in the supplied console.

## Immediate reboot cause

At console line 1603, NetBpfLoad reports that Android 25Q2 requires kernel 5.4. At console line 1702, init restarts the system with bpfloader-failed. The current Android 17 Connectivity source also raises the minimum to 5.10 at 25Q4. Permissive SELinux does not affect either version check.

## Source fix under validation

Connectivity now has an explicit ro.bpf.legacy_kernel opt-in, enabled by the spes system product. It selects the Android V networking feature path only on actual Linux 4.19 through 5.3. Kernel detection still uses uname. Unsupported BPF programs and maps remain subject to the existing loader checks. Platform compilation assumptions about newer kernels are bypassed only for the opted-in legacy path. This is a compatibility port and requires on-device BPF loading, network, VPN, firewall and tethering validation. It does not claim that all Android 17 networking features work on 4.19.

The change is required in packages/modules/Connectivity because both the APEX loader and netd consume these shared headers. The base manifest is unchanged.

Host tests exercised 4.19 with and without the opt-in, plus 4.14, 5.4 and 5.10. The tests passed. Android compilation and a new device boot remain pending.

## Other findings

* The binary pmsg log was decoded to pmsg-decoded.txt. Gatekeeper and Keymaster each report a RefBase strong-count ownership abort after a QSEECom shutdown. There is insufficient stack information to identify the responsible vendor destructor. Do not suppress global RefBase checks based only on these messages. Check whether the crashes recur after the immediate boot-loop fix.
* Four SELinux denials are present in the console, involving tracing, init.qti.early_init.sh, fingerprint data and apexd shutdown. The early-init executable label requires review for an enforcing image. These denials do not explain netbpfload's explicit kernel-version rejection.
* The data encryption-policy warning is followed by successful configuration of a replacement directory. No data wipe is justified by these logs.
* The recovery log shows slot A and mounted logical partitions. It contains the recovery session and cannot establish whether a later Android userspace boot succeeds.

## Requested diagnostic build

The eng lunch target is penguin_spes-cp2a-eng. Only eng adds androidboot.selinux=permissive. The userdebug and user configurations remain enforcing. The user requested rbe_auto for all subsequent builds. Policy compilation and VINTF checks remain enabled. The source tree is being restored in this workspace because the prior complete Android checkout is no longer present.

## LG reference review

The manifest commit f540de91790715537d220e190245f1e7870a1eb4 selects v60-archive/android_kernel_lge_sm8250 at aospa, whose Makefile reports 4.19.325. Its UAPI includes BPF_LINK_CREATE, BPF_MAP_TYPE_DEVMAP_HASH, BPF_MAP_TYPE_RINGBUF and BPF_PROG_TYPE_SK_LOOKUP. Those newer interfaces are absent from the selected spes kernel. The separate aospa_kernel_lge_prebuilt-sm8250 repository contains a Linux 5.15.220 Image.gz and cannot be used to infer the source kernel version.

The penguin17 timelm product sets ro.bpf.kver_override=5.10.239. AOSPA calcite Connectivity implements this property. Penguin celerity Connectivity does not. Merely copying the product property would have no effect here. Backporting the override without its associated kernel interfaces would advertise capabilities the spes kernel does not have. The current opt-in compatibility patch instead preserves real version detection and selects the older network feature path.

The LG manifest uses vauxite-865 display/media/audio and calcite legacy GPS/thermal variants. The spes port already retains that Qualcomm generation for display/media and the Bengal audio override. No LG partition, module, charging or firmware settings were imported.

The log's early-init entrypoint denial is addressed by labeling /vendor/bin/init.qti.early_init.sh as vendor_qti_init_shell_exec in the device policy. The new read-only networking property also has an explicit system policy type.

## Verification and remaining build blocker

Five real-version selection cases and six network API selection cases passed with host property/uname stubs. Both eng lunch forms and the unchanged userdebug/fallback paths passed a shell harness. These checks do not replace Android compilation or an on-device boot.

The requested eng OTA could not be compiled from the incomplete checkout. See SOURCE_SYNC_BLOCKERS.md and spes-eng-build.log. The RBE helper initialized successfully. The new image has not been generated or boot-tested.

## Reference-derived spes kernel change

Ported v60-archive/android_kernel_lge_sm8250 commit afc998ea98c8db2d7903950182034bad91a6b801 into the spes kernel. cgroup_storage_get_next_key previously tested a list_next_entry result for NULL, which cannot detect the head of a circular list. The fix uses list_entry_is_head and preserves ENOENT termination. The existing spes list helpers support this change. It is a generic BPF correctness fix, separate from the loader's Android version check.

The LG scheduler touch-boost fix was not imported because the corresponding schedtune_set_touch_boost implementation is absent from the spes kernel. The LG BPF_OBJ_GET correction was not imported because spes already accepts program opens with the corrected behavior.

The patched local_storage.o compiled successfully during a full standalone kernel validation. Image, DTB, module and full Android results are recorded separately after their build completes.
