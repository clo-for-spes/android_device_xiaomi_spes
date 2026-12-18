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

## Completed policy correction and final location metadata check

Exported device roles are attributes, so hal_client_domain cannot use them as
its concrete type argument. Move Qualcomm client membership assignments to
system_ext private policy using the actual priv_app, priv_app_36, platform_app
and platform_app_36 types; use the exported roles only in vendor allow rules.
Commit de71edb. Third full build passed neverallow/APEX policy/VINTF checks and
completed at 18:16:06 UTC, 14:52 duration, with rbe_auto enabled (199.85 MB down,
1 cache hit). The fresh merged policy confirms SDK-36 privileged/platform apps
are members of vendor_hal_perf_client.

Before publication, APK dependency review found an obsolete required
izat.xt.srv shared-library declaration in the historical location APK. That
library is not published in this platform. DEX analysis found zero external
Qualcomm/QTI class references: its corresponding server code is embedded.
Remove only that obsolete binary-manifest element, preserving all DEX bytes
and the other manifest entries, then re-sign through the normal app import.
The two remaining required libraries, com.android.location.provider and
services.core, are published and their JAR files exist in the product.
No placeholder library or missing-dependency flag is used. Vendor commit
2d962af, reproducible manifest transformer in device commit 12ca9de.
A final incremental full OTA rebuild is in progress.

## Image-level checks before delivery

The actual vendor filesystem image was opened read-only with debugfs and its
camera plugin extracted. It matches the repaired source byte for byte, SHA256
fde856ab1e986e97753b749a783e1855e953b1c7b503efac8579a1ff5173eb03.
The packaged BengalFrameworksOverlay APK has config_biometric_sensors array
size 0. The installed AIDL executable contains the new default-FPC fallback.
The signed location APK retains both real required libraries and no longer
requires izat.xt.srv. Its package/version and DEX code remain unchanged.
The generated vendor-boot command line has no androidboot.selinux=permissive.

The engineering policy retains upstream debug exceptions: su, qti-testscripts,
vendor_pdt_app, vendor-qti-testscripts, aoncameraservice_app,
vendor_hal_debugutils_default, vendor_cta_app and vendor_logkit_app. No camera,
fingerprint, system_server or netd domain is in the permissive list. Android global enforcing mode is configured with these upstream engineering
debug exceptions retained. No new permissive domain was added.

## Final successful build and public delivery

Final build exit 0 at 2026-12-18 18:31:33 UTC, 09:13 duration, through
build-spes-eng.sh using rbe_auto and penguin_spes-cp2a-eng otapackage.
RBE reports 203.54 MB down, 3.69 MB up, 1 cache hit and 1 remote execution.
Final build log: spes-eng-enforcing-build.log. Previous successful policy/
image validation log: spes-enforcing-hardware-policy-success.log.

Full OTA PenguinOS-spes-Android17-eng-enforcing-hwfix-20261218.zip:
1641463262 bytes, SHA256
7d9f5b4d2c4a3b8f0c80f366b0ca76f764da6b9d8b5c8da1470eeb273c4db399.
ZIP integrity passes. Its boot and vendor_boot partitions were extracted and
verified against operation and manifest hashes, then compared to target files.
Boot SHA256 cdd329509c72db8675c1d3af90934f64ca5cc25a8ee0040b69268ff429a26f46.
Vendor-boot SHA256 44703d3b8d930059d2bbc7a742df17d35cba9e66ad9b7ddb7d73260a22634a88.
Actual payload vendor-boot command line has no permissive override. The
payload kernel matches product output and remains #3, Dec 18 16:13:40.

Matching image ZIP PenguinOS-spes-eng-enforcing-images-20261218.zip:
40931155 bytes, SHA256
70922e7c86decfd1acc710d730f92da7bb8bc3aafc7bec15635de84a493477a7.
Archive CRC and exact entries verified: boot.img (134217728 bytes),
vendor_boot.img (100663296 bytes), SHA256SUMS.txt and FLASH.txt.

Both artifacts and checksum sidecars uploaded using rclone to
 gdrive:miku_servers/PenguinOS-spes
Remote MD5 values match local ZIPs. rclone link enabled public access;
unauthenticated Drive requests return the correct filenames.
OTA https://drive.google.com/file/d/1uKT5lfoJN6cculMvXJ_shRbRybTYbOU5/view
Images https://drive.google.com/file/d/1HWMVDiEIjmVXQUrEZq6rTi1Jkpn9gTkS/view

Install the complete OTA, then extract the small image ZIP and flash both
boot.img and vendor_boot.img to the current slot from bootloader fastboot.
The device uses recovery-as-boot; no separate recovery image is required.
After Android starts, verify getenforce returns Enforcing and boot completion
returns 1. Keep userdata intact. Test fingerprint enrollment/unlock, both
cameras, Bluetooth pairing/audio and location on the phone. Build/packaging
checks are complete; runtime hardware results for this image remain pending.
