# Redmi Note 11 (spes and spesn) on PenguinOS celerity

## Layout decision before porting

Keep the AOSPA split for device and vendor, the Xiaomi policy and hardware trees, the bundled Parts apps and the matching source kernel. The strongest evidence is PenguinOS itself. Its celerity vendor/aospa/products/spes/beans.xml selects the same vauxite split as AOSPA calcite. Sky and marble also use the aospa product family. PenguinOS provides device/qcom/common, device/qcom/sepolicy and sepolicy_vndr. The resolved base has no hardware/qcom-caf/common and no hardware/xiaomi. Bengal inherits Kona's hardware/qcom/{display,gps,media} and overrides audio. A flattened port would need to replace the CAF configuration, matrices, Lineage policy, power, lights and Parts integration together. The fewer repositories would cost several unverified HAL changes.

All five Sehraan trees were searched for sm6225-common. No tracked file references it. The single device tree contains its own fstab, properties, HAL configuration, policy and partition definitions. The vendor tree has one generated makefile and 1,136 proprietary entries. Comparing against both split roots, 513 paths overlap the device vendor tree and 388 overlap the common vendor tree including generated files. 720 entries match by path and object ID in the merged comparison. Device-only and common-only paths are both represented. Keep both originals when relative names collide, including Android.bp and the extraction lists.

## Product and platform

Use the Android 17 base (manifest celerity, AOSP tag android-17.0.0_r1) unchanged. Add penguin_spes locally with core_64_bit, aosp_base_telephony, device.mk and vendor/aospa/target/product/aospa-target.mk, keeping the existing aospa_spes entry intact. build/make/envsetup.sh selects cp2a for two-part lunch combinations. Use the explicit three-part target and m otapackage, the unsigned path in vendor/aospa/build.sh. The latter script hardcodes aospa_ filenames. Stock lunch runs barista for the suffix spes and can generate duplicate checkouts alongside spes.xml. Use a device-local shell entry point to avoid a second manifest writer.

Expand the product, bengal.xml and kona.xml into one local manifest. Keep one audio project (vauxite-bengal) and replace the actual celerity thermal project by path. The obsolete AOSPA thermal removal would not match the current base. Use existing remote definitions and depth 1.

## Kernel and compatibility

Sehraan prebuilt at 9d52dcd6724740422eda15b5f25132ffa0d17f20 contains Linux sources and fragmented defconfigs. No tracked Image, Image.gz, DTB, DTBO, .ko or modules.load exists. Its Infinity BoardConfig also requests a source build. Use AOSPA 4.19.325, vendor/spes-perf_defconfig, standalone clang 14, Image.gz and header v3. The DTS Makefile pairs the spes, spesn and SM5602 overlays with khaje.dtb. Neither split tree supplies a ramdisk module list. Check resolved modules and produced images separately. Keep launch API 30 and FCM 5, partition sizes, existing rollback locations, NFC SKU and camera stack unless validation demonstrates a specific problem. No boot evidence is assumed from either upstream.

## Decisions after inspecting the Android 17 build

* The initial FCM 5 choice above is superseded. Penguin ships no level 5 framework matrix. Its level 6 matrix covers 4.19 and level 7 starts at 5.10. Use level 6 for both device and kernel and retain launch API 30. Keep VINTF kernel enforcement and SELinux checks enabled. This still requires the generated compatibility checks to pass.
* Use the vanilla product configuration with TARGET_DISABLES_GMS. No Google package bundle was requested. Retain the existing platform product and add the new lunch target alongside it.
* Keep the split camera application and firmware. Use the platform legacy provider libraries to avoid two implementations at one install path. The camera project already carries the same arm64 campostproc object. The device supplies the arm32 copy.
* Keep both SKU paths. Use ST NFC AIDL on k7tn, with NFC feature declarations under its ODM permissions directory. The base ST module supplies a vendor fragment. Physical NFC and non-NFC SKU checks remain necessary.
* The two upstream Xiaomi sets carry identical hvdcp_opti and cnss-daemon objects. The common QTI replacements have the same DT_NEEDED sets on Bengal but different bytes. Retain the matching Xiaomi binaries, with Make executable overrides to keep Soong from generating symbol copy edges for both copies. Recheck the installed bytes after packaging.
* Use the requested rbe_auto helper for host compilation. It patches wrapper paths in build/make and build/soong and restores a host-only binary directory in prebuilts/remoteexecution-client. Those edits cannot be made in device configuration because the wrapper is chosen during host bootstrap. Keep the host commits on penguin-spes-rbe. The helper restores its own untracked client from the user's cache. Do not commit credentials or client binaries.
* The two Qualcomm policy sources label the same Bengal paths. Include both through the device configuration and merge only non-overlapping board entries. Keep the shared platform repositories unchanged. Use the existing legacy FastCV header module and retain the encoder implementation.
* Adopt Sehraan’s ST NFC libbase dependency after the Android 17 ELF checks identified the exact missing symbol. Retain the offline charger from the split tree and implement its two removed system ABI functions locally.
* Keep VINTF kernel enforcement. The K7T kernel Makefile hardcoded a different stock configuration in IKCONFIG. Restore the standard KCONFIG_CONFIG dependency so the embedded metadata describes the actual binary. Use the legacy HIDL GNSS service's declared versions alongside Penguin’s AIDL matrix.

* Enable software PAN using the existing ARM64_SW_TTBR0_PAN implementation to satisfy the enforced FCM 6 requirements. Hardware PAN remains enabled. Final OTA VINTF checks passed.
* The successful full build used SOONG_NINJA=ninja with rbe_auto after Siso stalled in output-directory preparation. This is a host executor setting. The build uses the standard development test keys and has not been boot-tested on a phone.

* Published the port under Sehraan on penguin-spes-android17 branches. Port commits were reauthored as Sehraan Manzoor using the account-linked no-reply email. Original upstream authors are preserved. The successful OTA source trees are unchanged. See PUBLISHED_SOURCES.md and bringup/commit-map.json for the publication revisions.

* Removed all port-specific RBE source changes at the user’s request. Reverted the build/make and build/soong wrapper commits, restored the base manifest’s build repositories by removing both local fork overrides, and deleted the untracked buildbuddyfix client directory from this checkout. The original successful build records describe the historical RBE run. The external user-provided ~/.rbe helper and its cache are unchanged. No build has been run after this removal.

## Confirmed Rust BPF loader compatibility failure, December 18

Restore the ring-buffer test object's original kernel 5.10 minimum in the Rust loader. Preserve critical=true and normal loader failure policy for supported kernels. Prefer this source-level version gate over a large ring-buffer/BPF helper kernel backport: the existing C program already declared this minimum, the 4.19 kernel rejects the unsupported map, and the test has no hardware functionality. Do not spoof kernel version or remove BPF checks. The shared system/bpf loader change is needed because device packaging cannot repair its lost object-version semantics.

## Healthd BPF filter on the 4.19 verifier

Keep the critical power-supply filter and restore its intended unrolled scan. Move zero initialization outside the scan to fit 3607 instructions within the legacy 4096 limit without shrinking the 256-byte scan window. Preserve native accept/drop behavior, confirmed by 24665 comparisons. Prefer this small shared hardware/interfaces fix over backporting bounded-loop verifier support into the kernel or disabling the critical filter. The actual Android-generated object passes the structural audit; phone verifier acceptance remains to be tested.

## Networking map schema after animation crash

Use actual platform API for BPF map creation in both loader implementations. Java NetworkStatsService follows actual SDK and requires the newer ordinary configuration maps. Retain the legacy opt-in API for compatible program variants, plus existing map kernel bounds and unsupported-map checks. Do not suppress Java initialization exceptions or create placeholder empty maps after the loader. Full Android 17 local-network enforcement is not established on the legacy program path and must be evaluated independently from successful boot.

## Kernel/userspace local-network event ABI

Resolve native event-reader abort by adding actual ring-buffer map and copy-output support plus 4.19 local-network producer variants. Prefer the copy-output path over importing newer verifier pointer allocation tracking for reserve/submit. Keep real kernel version, feature checks, local-network map decisions and fatal load errors. Shared kernel, Connectivity and device opt-in changes are all required. Other ring-buffer maps remain kernel-gated; this is not a claim of full Android 17 BPF coverage. See RINGBUF_OUTPUT_PORT.md.

## Ring-buffer retry uses the verified OTA boot partition

The running phone banner is the retained pre-port December 17 #1 kernel; the
actual ringbufport payload embeds December 18 #2. Keep the existing backport
and provide the payload-verified boot.img directly to eliminate the proven
kernel/userspace mismatch before changing map validation. Do not infer that the
allocator failed on the new kernel from logs produced by the previous kernel.
See RINGBUFPORT_PHONE_REVIEW.md for exact image/kernel hashes and limitations.

## Match netd initialization to the explicit networking backport

Kernel #2 now passes NetBpfLoad on the phone. Its next reset is proven to be netd1shot SIGABRT at the separate 25Q2 minimum-kernel check. Permit the same legacyRingbufOutput capability used by the loader in BpfHandler, preserving subsequent real-kernel map/program/cgroup validation and failure behavior. Shared Connectivity commit e67a5c0a09 is necessary because device configuration cannot override the native library guard. Deliver the full OTA for its updated Tethering APEX.

## Gate unsupported loopback telemetry and adapt mapped allocations to 4.19

The program path explicitly remains 25Q2 without SK_STORAGE. Gate the optional 25Q4 loopback telemetry collector on that same capability rather than create an unused map or claim newer cross-profile enforcement is implemented. Local-network permission/event support remains enabled. Adapt the LG ring allocator to the actual spes memory manager: PageKmemcg shares _mapcount here but not in the reference tree. Use GFP_KERNEL for user-mapped pages, retaining BPF memlock accounting. See NETDGATE_ANIMATION_REVIEW.md.

## Booted-phone hardware fixes and enforcing engineering build

Prefer the actual declared AIDL fingerprint service over inherited HIDL
configuration, and support the device's stock default FPC module. Retain the
working HIDL GNSS HAL and package a historical dual-backend Qualcomm client;
a full AIDL GNSS migration would expand unverified firmware/HAL changes.
Remove its obsolete unused izat.xt.srv requirement without altering DEX code.
Repair the camera plugin's malformed ELF mapping instead of disabling CFI.
Restore intended legacy app/HAL access across the Android 17 vendor-policy API
boundary with device public roles and platform-private concrete bindings.
Keep unsupported optional performance probes denied. Android global SELinux
is configured enforcing; upstream engineering debug domain exceptions remain.
Bluetooth's observed crash requires a shared test-app source fix for permission
sequencing. No Bluetooth system-service crash was recorded. These decisions
address the supplied evidence; physical hardware tests remain required.

## December 19 userdebug and native process-start blockage

New logs identify native app-zygote aborts, 112137 connection retries and Bluetooth app binding timeouts. Correct the native capability-drop loop using libcap runtime kernel capability count; supported drops still enforce original failures. Build optimized userdebug while preserving the existing enforcing hardware fixes. Add only observed SystemUI property/status and USB-directory reads. No unverified controller blob swaps, global zygote-disable flags, thermal bypass or bandwidth-unit remapping. The missing panic tombstone and absent successful Bluetooth process startup mean fresh phone testing must confirm causality and remaining radio behavior.
