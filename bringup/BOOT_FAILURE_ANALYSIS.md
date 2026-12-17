# spes boot failure investigation

The supplied console comes from Linux 4.19.325-vauxite built on 2026-12-15. The kernel reaches Android init, mounts data and activates the networking APEX. This is a userspace-triggered reboot, with no kernel panic visible in the supplied console.

## Immediate reboot cause

At console line 1602, NetBpfLoad reports that Android 25Q2 requires kernel 5.4. At console line 1702, init restarts the system with bpfloader-failed. The current Android 17 Connectivity source also raises the minimum to 5.10 at 25Q4. Permissive SELinux does not affect either version check.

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
