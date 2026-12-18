# Booted phone: performance, fingerprint, camera and enforcing SELinux

Evidence: /home/ubuntu/avcdenied.txt, booted_log.txt and logcrash.txt.
The 1,761,085-line boot log records sys.boot_completed=1 at 22:19:42.
This confirms the prior image completed Android startup on the phone.
The next build is penguin_spes-cp2a-eng with global enforcing SELinux.

## Confirmed causes and changes

1. Fingerprint: inherited Qualcomm Bengal overlay declares a HIDL fingerprint
sensor (0:2:15) while the device packages the Xiaomi AIDL IFingerprint service.
The framework repeatedly polls the absent HIDL service: 1,401,266 warnings from
HidlToAidlSensorAdapter plus over 27,000 active-user failures. Clear the inherited
HIDL sensor array in the device overlay (priority 850 versus Qualcomm 500).
The AIDL wrapper also tries only named implementations, while spes ships its
FPC implementation as fingerprint.default.so (exports HMI). Add the standard
hw_get_module_by_class fallback with a null class, after named modules fail.
Commits sm6225-common 8aaab5c, hardware/xiaomi bc5bbb2.

2. Location: 1,419 RuntimeException gnssService-is-null crashes. The current
Qualcomm app requests an AIDL backend, but the selected Bengal service is HIDL.
Package the historical QSSI 15 app from vendor/qcom/common revision 7065ecaacd2623b25c0c9cef0f8ef74607bfac82,
path system/gps/proprietary/system_ext/priv-app/com.qualcomm.location/
com.qualcomm.location.apk. Its DEX code is verified to choose HIDL/AIDL based
on LocIDLClientBase.getIDLServiceVersion, including the EsStatusReceiver path
in the recorded crash. Platform-sign it and override the incompatible app.
No GNSS service is disabled. Existing permissions and framework libraries
remain in place. Commits sm6225-common c378a99, vendor common 2a12c9e.

3. Camera: four provider SIGSEGVs in __cfi_slowpath with a null callback, from
CamX::ChiNodeWrapper::ProcessingNodeInitialize. The log also reports an empty
hash table loading com.qti.node.mialgocontrol.so. Its relocated PT_LOAD has
file offset 0x9d5060 and virtual address 0x9e3000, incongruent modulo 4096.
Although the on-disk GNU hash is valid, the malformed mapping shifts dynamic
metadata at runtime. Repair by padding before that segment and updating only
file offsets/header positions. Runtime virtual addresses, contents and CFI
checks remain intact. Add an idempotent extraction fixup for reproducibility.
Verified every LOAD is congruent and the GNU hash is readable via its runtime
virtual-to-file mapping. No other misaligned LOAD was found in the spes vendor
shared libraries. Commits vendor/spes 3e5e00c, device/spes 43dbcc5.

4. Bluetooth: the channel-sounding test app requests runtime permissions then
immediately starts Bluetooth enablement before BLUETOOTH_CONNECT is granted.
Two app crashes match this sequence. Gate adapter access on granted permission
and retry after the permission callback. Shared Bluetooth source change is
required because device configuration cannot correct asynchronous Java control
flow. Commit packages/modules/Bluetooth 288115cfff. This does not implement
channel sounding on unsupported hardware or alter the Bluetooth system service.

## Denial review

The separate AVC file contains battery/health reads, while the full boot log
contains 24 distinct permission/source/target/class groups. Correct the broad
sysfs_wakeup label on the BMS supply root to vendor_sysfs_battery_supply; keep
actual wakeup children labeled sysfs_wakeup. Existing health policy already
allows the battery type. Allow PowerInsight read-only battery files. Add the
observed read-only camera properties (aac_drc_prop and ab_update_gki_prop).

Android 17 introduces priv_app_36 and platform_app_36. Use the public *_all
attributes to preserve intended privileged/platform performance client roles
and platform-app DPM/display-property access. Give system_server the existing
Snapdragon service client role. Apps outside supported performance client
roles retain their access boundary; optional perf2 discovery probe audits are
suppressed explicitly. Those probes are not counted as functional grants.
No audit2allow blanket policy, permissive HAL domain or neverallow bypass.
Commits common 7a7978d and device 920a1be/86735c8.

## Enforcing build

Remove androidboot.selinux=permissive from eng BoardConfig and remove the
explicit permissive recovery declaration (common 3f10c94). The platform's
standard eng su debugging domain remains a platform-defined exception; Android
and the HALs use global enforcing mode. Persistent diagnostics stay installed.
Build through build-spes-eng.sh, which sources rbe_auto. Full build/policy/
packaging results are pending. No phone functionality is claimed verified for
these changes until the new enforcing image is tested.

Eng build overhead remains; the identified polling and crash storms explain
major observed load, but this does not establish every source of UI jank.

## Build fix: platform/vendor API visibility

The first full build compiled fingerprint and the Bluetooth app but stopped
on unknown priv_app_all and hal_camera_default types in policy scopes.
The device vendor policy uses an older board API, which does not export the
new app-domain attributes. Export device-specific public system_ext roles,
bind the old and SDK-36 private app types in system_ext private policy, and
consume only those roles in vendor HAL client/socket rules. Camera property
rules use the public hal_camera_server attribute. Commit 5223dca.
No platform base policy or frozen API snapshots were changed and no check
was skipped. First attempt log spes-enforcing-hardware-attempt1.log; retry
is using rbe_auto. Updated source trees are on spes-eng-enforcing branches.
