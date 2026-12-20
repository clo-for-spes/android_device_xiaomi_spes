# PenguinOS Android 17 for Redmi Note 11

Build from the workspace root using the existing local branches and the host's RBE setup.

```bash
unset ALLOW_MISSING_DEPENDENCIES
source ~/.rbe/rbe-auto.sh && rbe_auto "$PWD" && lunch penguin_spes-cp2a-userdebug && m -j24 -k40 otapackage
```

The base manifest remains at celerity. The local manifest selects the 14 split dependencies. Upstream revisions alone omit the local port commits. Keep the local branches when syncing. The sync, standalone kernel and full build logs are spes-sync.log, spes-kernel.log and spes-build.log.

## Source comparison

The compressed TSVs named spes-*-diff.tsv.gz list every distinct changed relative path, modes, Git blob IDs, baseline contributors, disposition and reason. The device and vendor comparisons each combine both split roots, retaining both objects for a collision. Both built-in parts/ trees are compared together against XiaomiParts with that prefix removed. A move between paths appears as a removal and an addition. This is a conservative path and dependency review. Binary compatibility and individual kernel changes have not been tested on hardware.

| Comparison | AOSPA vauxite | Sehraan | SAFE | RISKY | SKIP |
|---|---|---|---:|---:|---:|
| Device | 2aff7ab + 7896597 | infinity 498225f | 1 | 323 | 23 |
| Vendor | 8ca0ad2 + 18b11ee | lineage-24.0 0c45364 | 98 | 648 | 0 |
| Hardware | 70c74dd | lineage-24.0 b325021 | 2 | 173 | 118 |
| Parts | both device roots | lineage-24.0 bc2a55c | 0 | 0 | 137 |
| Kernel | 0796755b7 | prebuilt 9d52dcd67 | 12 | 8258 | 3 |

* SAFE includes 98 vendor binaries and 12 kernel files with identical bytes and Git mode changes only. Retained existing permissions. Of 720 identical vendor objects, 622 also have identical modes. Imported the virtual input filter and sensors V3 changes. ClearKey APEX was ported from the mixed device configuration. The selected Bengal HAL already disables compressed capture.
* RISKY items remain on the split implementation unless a build fix below covers them. The alternate kernel is source-only. Its config fragments, different drivers and board interface changes need joint validation. The TGKMIXM blob refresh mixes NFC SKU files, Qualcomm components, binary fixups and new face authentication dependencies. No unverified cross-SKU binary replacements were made. The Bluetooth 7.0 include and media profile from the flat tree do not match the split policy and Khaje media selection. Kept partition definitions, init, vendor properties, calibration and SKU overlays together.
* SKIP covers Infinity product inheritance and branding, Lineage resource dependencies, duplicate Parts packages, unrelated hardware and upstream tooling. No Lineage or Infinity product is selected.

## Local changes and build fixes

* device/xiaomi/spes registered penguin_spes and a device-local Bash lunch entry to avoid duplicate projects from barista (4ab904c). Fixed the product and system property separator (9b097aa). Added the fingerprint and haptic virtual input exclusion file and corrected its copy continuation (e0d8d26, a7ea708).
* The removed ST NFC product include blocked lunch. Switched to the available modules, corrected SKU ordering and aligned the FCM level (e852ba7, d4e6d2c). Common VINTF and ClearKey changes are in 91af390.
* Removed invalid Soong namespace imports from common vendor declarations and extraction code (2b606c1, b2cd7c0). The legacy display and media providers use the global namespace.
* The sensors multihal linked two AIDL versions. Updated hardware/xiaomi and the common matrix together (18805e5, 7edec3f). Enabled legacy ION and its supplied policy (ed064ea).
* Kernel commit fd909d656 exposes existing module defaults for the packaging scripts. The standalone out-of-tree build produced Image.gz, khaje.dtb, spes, spesn and SM5602 overlays, lcd.ko and tcp_bic.ko. Neither module is on an early boot list. The resolved config was unchanged.
* Fixed duplicate camera outputs and extraction records (92c60ea, db7515b). Moved the two stock daemon declarations into device Make rules and marked the blobs extraction-only (4bec4a6, 3341695). A concurrent first RBE graph generation still contained the prior declarations. Regeneration cleared both duplicate-symbol failures.
* The host helper applied its Make and Soong wrapper configuration locally (41c559c, 7e58a85). The client recorded STATUS_REMOTE_EXECUTION and cache hits in the full OTA run. Missing dependency checks remain enabled.
* Renamed the unifdef constant-expression flag to avoid the C23 constexpr keyword in the Android host compiler. Verified with Clang in gnu23 mode.
* The QTI display and media builds exposed a duplicate sched_param definition against Bionic. Adapted the newer kernel header split with a kernel-only guard in a9fd060df. The host compiler fix is a3c3e2ba3.
* The second RBE pass ended with eight failures. In fc69525 the common tree keeps both Qualcomm policy includes and replaces only the overlapping Bengal supplement. The 18 duplicate genfs labels and 17 repeated file labels are supplied by sepolicy_vndr. Six genfs and 11 block labels and three policy files remain in the supplement.
* Both encoder architectures require fastcv.h. The Qualcomm Android.mk traversal stops at the immediate children of vendor/. Device commit 3262ef4 includes the provided legacy header module directly, preserving encoder mirroring and the stock FastCV libraries.
* Device d93eb73 and vendor b522576 restore the old libbase functions with DT_NEEDED entries and corresponding extraction rules. Both ST binaries now match Sehraan byte for byte. The system charger needs a system library because the supplied libbase_shim is vendor-only. The charger wrappers forward to the current libbase. Kept ELF validation enabled.
* Compared the staged cnss-daemon and hvdcp_opti with the stock Xiaomi binaries. Both SHA-256 digests match.
* Kati rejected a second my-dir call after the legacy include. Device commit ea9259f restores the explicit path.
* checkvintf on the staged files exposed missing QTI HIDL GNSS versions and a mismatch between the compiled kernel and its embedded config. Common commit e34f050 adds the gnss_vendor interfaces exported by the 4.3 service. Kernel commit 3ff37b9f5 removes the K7T stock_defconfig substitution. The active kernel already enables Sony force feedback, GPU memory tracing, XFRM migration and ChaCha20-Poly1305 and omits paranoid networking.
* Android 17 rejects Binder grants involving hwservice labels. Updated Xiaomi display rules to target hal_graphics_composer_server, which registers the display config service. Removed radio's invalid MiSys service-label Binder rule, retaining its existing hal_misys_default call and service lookup permissions. Both recovery and precompiled policy checks remain enabled.
* Full OTA generation reached check_target_files_vintf and required CONFIG_ARM64_SW_TTBR0_PAN. Enabled the existing software PAN implementation in vendor/spes-perf_defconfig. Hardware PAN remains enabled. VINTF enforcement is retained.
* The next Siso attempt stopped before executing actions. A SIGQUIT diagnostic captured the scheduler blocked on ensureOutDirs while its worker was in filesystem stat. Retrying through SOONG_NINJA=ninja, the supported Soong executor setting, with rbe_auto and missing-dependency checks retained.

## Successful full build

The full OTA build exited 0 on 2026-12-15 at 13:16:53 UTC after 1 hour 17 minutes 7 seconds. It used rbe_auto, penguin_spes-cp2a-userdebug, SOONG_NINJA=ninja and m -j24 -k40 otapackage. Final RBE statistics recorded 59.39 GB downloaded, 1.88 MB uploaded, 125161 cache hits, 344 remote executions and 279 local fallbacks.

The OTA is out/target/product/spes/penguin_spes-ota.zip, 1592823940 bytes. SHA-256 is a7cfd985e61de73ba8996b2a0c65f8849a92c3787c7ec353086a9a07169ab9d2. unzip -t passed. Metadata declares Android 17, SDK 37, AB OTA, spes and spesn, userdebug and development test keys. SELinux recovery and precompiled policy, APEX policy tests and OTA VINTF checks passed. Missing-dependency checks remain enabled.

The packaged kernel contains the actual build configuration including software PAN. lcd.ko and tcp_bic.ko are staged under system/lib/modules. Neither device tree has an early ramdisk module list. The staged cnss-daemon and hvdcp_opti hashes match the Xiaomi originals. No physical device boot, radio, camera, NFC, charging or OTA-install test has been performed.

* Published the port under Sehraan on penguin-spes-android17 branches. Port commits were reauthored as Sehraan Manzoor using the account-linked no-reply email. Original upstream authors are preserved. The successful OTA source trees are unchanged. See PUBLISHED_SOURCES.md and bringup/commit-map.json for the publication revisions.

* Removed all port-specific RBE source changes at the user’s request. Reverted the build/make and build/soong wrapper commits, restored the base manifest’s build repositories by removing both local fork overrides, and deleted the untracked buildbuddyfix client directory from this checkout. The original successful build records describe the historical RBE run. The external user-provided ~/.rbe helper and its cache are unchanged. No build has been run after this removal.

* Restored absent Android 17/26Q2 platform and toolchain checkouts through spes-build-fallbacks.xml after the original CLO pins remained inaccessible. The base manifest is unchanged. Exact replacement revisions are in PLATFORM_FALLBACKS.md. These platform substitutions require full compilation and hardware validation.
* Repaired interrupted SwiftShader and VIXL index/checkouts from their existing pinned commits. Restored the standard remoteexecution-client module alongside the helper's untracked buildbuddyfix client. Missing-dependency checks remain enabled.

* Complete permissive eng OTA succeeded on 2026-12-17 using rbe_auto. Verified ZIP integrity, VINTF compatibility, packaged permissive command line, legacy networking loader and integrated kernel. See SPES_ENG_REBUILD_RESULT.md for the artifact, checksum, platform substitutions and hardware test limitations.

## After-flash first-stage diagnostics

Confirmed a shared init command-line parser bug using sizeof(std::string) instead of its length, producing the observed malformed recovery reboot target. Fix in system/core is required outside device repositories. Enable printk.devkmsg=on only for eng to preserve fatal output after the kernel default ten-message burst. The original first-stage failure remains unidentified. See AFTER_FLASH_REVIEW.md.

## PRNG coldboot race from after-initdiag capture

First stage now completes and APEX decompression progresses through 10.38 seconds. No terminal reboot/panic is captured. Fix confirmed prng_seeder one-shot open before ueventd coldboot by a device-local system_ext service override waiting up to 30 seconds for the real hardware RNG. Preserve entropy source and service permissions. Init script verifier and whitespace checks pass. Rebuild and device validation pending. Sensor RPC retry spam remains unresolved and is not proven causal. See AFTER_INITDIAG_REVIEW.md.

## After-prngfix phone capture

APEX activation succeeds with 40 packages, classpath and art_boot complete, then odsign requests a signing key through keystore. The captured log ends before key-generation completion. No recorded fatal/reset reason and no PRNG timeout exhaustion. Document findings in AFTER_PRNGFIX_REVIEW.md. No speculative runtime changes or new build from these logs.

## Persistent eng diagnostics after inconclusive pstore

Add an eng-only early-init recorder saving bounded logcat, kernel snapshots, properties and process wait states under /metadata/spes-boot-debug. Increase the eng kernel ring using log_buf_len=1M. Recovery can read this trace without decrypting userdata. Keep signing/encryption and normal init sequencing intact. Shell and init verifier pass; full RBE build pending. See BOOT_CAPTURE.md.

## December 18 confirmed BPF reboot

Persistent trace proves APEX and signing succeed. Rust bpfloader aborts on the critical ring-buffer test map and init explicitly reboots bpfloader-failed. Restore the original test program minimum kernel 5.10 with an object-level version gate in system/bpf, retaining critical failures on supported kernels. Three host Rust regression checks pass. Complete RBE rebuild pending. See DEC18_BPF_REBOOT.md.

## After BPF-fix short phone trace

Fresh slot-A trace ends at 6.78 seconds during CAPEX decompression, before odsign and BPF. No recorded terminal crash/reset. Cannot assess the restored version gate yet. Retained fingerprint timestamp matches the incremental rebuilt target files, so it is not proof of a mismatched image. Document controlled next capture in AFTER_BPFFIX_REVIEW.md; no speculative runtime edits.

## Critical healthd BPF filter compatibility

Retry proves Rust test gate works. The vendor critical healthd filter then fails the 4.19 verifier on a loop and reboots after its 20-second failure delay. Force unrolling and move safe zero padding initialization outside the loop, preserving the full scan window and critical policy. Generated code has 3607 slots, no CFG cycles or JMP32; 24665 native semantic comparisons pass. Shared hardware/interfaces source fix required. See HEALTH_FILTER_BPF_REVIEW.md. Full OTA pending.

## System-server restart on boot animation

Health BPF fix passes and bpf.progs_loaded=1. NetworkStatsService initialization repeatedly crashes opening the missing local_net_access map. Legacy API gating suppressed Android 17 maps required by real-SDK Java services. Use actual platform API for both map-loading paths while preserving kernel checks and legacy program selection. See ANIMATION_NETWORK_MAP_REVIEW.md. Complete RBE rebuild pending.

## Native local-network ring-buffer crash after map fix

Phone test gets past NetworkStatsService but system_server now aborts in LocalNetEventHandler::GetRingbuf opening the kernel-gated local_net_note_op_ringbuf. Local-network permission flag is enabled in cp2a. Current legacy program path is incomplete; do not suppress the listener or claim successful boot. No new speculative build. See NETMAPSFIX_RINGBUF_REVIEW.md.

## Local-network event transport and enforcement port

Backport ring-buffer map/mmap/poll and copy-output/query helpers from the referenced LG kernel to spes 4.19 with memory accounting, restricted mappings and map/helper verifier checks. Add explicit opt-in 4.19 networking variants retaining local-network permission lookup and UID event output without SK_STORAGE or reserve helpers. Device advertises ro.bpf.ringbuf_output=true. Final standalone kernel and host behavior/ABI/BPF structure checks pass. Full OTA pending. See RINGBUF_OUTPUT_PORT.md.

## Ring-buffer port phone result

New phone logs prove NetBpfLoad fails creating local_net_note_op_ringbuf with EINVAL at 6.36 seconds, followed by an explicit bpfloader-failed reboot at 26.36 seconds. APEX/signing complete. The exact rejected map attribute is not recorded; no speculative runtime fix or rebuild from this review. See RINGBUFPORT_PHONE_REVIEW.md.

## Correct ring-buffer phone test kernel mismatch

Direct payload extraction and decompression prove the phone ran the December 17
pre-port kernel #1 while the full ringbufport OTA carries December 18 kernel #2.
This explains the unsupported map creation and means the allocator has not yet
been phone-tested. Correct the previous review with exact payload/kernel hashes
and deliver the verified OTA boot partition for direct current-slot flashing.
No speculative source ABI patch or unnecessary rebuild. The complete OTA was
already built with rbe_auto. See the resolved section of RINGBUFPORT_PHONE_REVIEW.md.

## Corrected kernel reaches netd startup

Fresh pstore confirms kernel #2 and successful BPF loading, then a native netd1shot abort at the remaining 25Q2 minimum-5.4 check. Align BpfHandler with the existing explicit legacy ring-buffer capability, retaining all map/program/cgroup runtime checks. Connectivity e67a5c0a09. Full rbe_auto OTA rebuild in progress. See KERNEL2_NETD_GATE_REVIEW.md.

Netd gate fix OTA completed via rbe_auto at 15:37:59 UTC, 07:31 duration, 127 remote executions. ZIP integrity and extracted payload boot hash pass; the signed Tethering APEX contains the rebuilt library. Artifact PenguinOS-spes-Android17-eng-netdgatefix-20261218.zip, SHA256 d8cfdc03cec11c9eeb6a2188d5cf0fcd742630a29e6829f863f42ce7cfb1ad7b. Install the full OTA; boot image is unchanged from the already-flashed kernel #2. Phone boot remains unverified.

## Netd passes; loopback collector crash and mapped-page accounting

New phone logs confirm netd starts, then system_server aborts opening the unsupported loopback telemetry ring. Gate its JNI startup to match the explicit 25Q2 legacy program interface (Connectivity a09a331e29); newer loopback telemetry/socket-storage enforcement remain unported. Kernel bpf-map VMAs also show negative mapcounts from __GFP_ACCOUNT colliding with PageKmemcg/_mapcount on 4.19. Use ordinary mapped pages while preserving map memlock accounting (kernel 8bd9c96a7). An isolated target-definition host reproducer matches the observed -509 and normal alias/fork/unmap counts. Full rbe_auto OTA rebuild in progress. See NETDGATE_ANIMATION_REVIEW.md.

Loopback/mmap OTA build succeeded with rbe_auto at 16:17:44 UTC, 04:35 duration. Final ZIP integrity, signed APEX library and actual payload boot/kernel checks pass. Kernel is now #3, December 18 16:13:40. Deliver full OTA plus matching boot ZIP. Audited all three native Connectivity ring-buffer consumers and actual-kernel cgroup/stats fallbacks together; no additional confirmed fatal mismatch found there. Phone boot remains unverified. See NETDGATE_ANIMATION_REVIEW.md for artifact checksums and remaining unsupported features.

## Booted phone hardware and enforcing build

Phone log confirms boot completion. Fix fingerprint HIDL-overlay/AIDL-service mismatch and missing default FPC module fallback, replace AIDL-only location app with the compatible historical dual-backend client, repair misaligned camera ELF metadata, and fix the Bluetooth test-app permission race. Correct battery labels and required readonly/property/HAL client access for Android 17 app domains. Switch eng and recovery to enforcing. Preserve intended policy boundaries for optional perf probes. Complete RBE build and device validation pending. See ENFORCING_HARDWARE_REVIEW.md.

Enforcing build attempt 1 exposed policy visibility errors at the old vendor API boundary. Exported device system_ext roles for SDK-36 app domains and changed camera reads to the public camera-server attribute (5223dca). No neverallow bypass or base policy edit. RBE retry in progress.

Policy retry corrected concrete-type versus attribute usage (de71edb) and passed all build policy checks. Final pre-upload APK review caught obsolete izat.xt.srv requirement: removed the unused manifest declaration while preserving every DEX byte and confirming both remaining required libraries exist (2d962af/12ca9de). A final full OTA rebuild is running. Verified repaired camera plugin inside the actual vendor filesystem image and the empty HIDL sensor array in the packaged RRO. Upstream engineering debug permissive exceptions are documented explicitly; functional HALs are not permissive.

Final eng enforcing OTA completed successfully via rbe_auto at 18:31:33 UTC, 09:13 duration, 1 remote execution/1 cache hit. ZIP integrity, payload boot/vendor_boot hashes, image contents, camera plugin inside vendor image, fingerprint executable/overlay and required location libraries are verified. Both artifacts uploaded to Google Drive with matching remote checksums and public links verified. See ENFORCING_HARDWARE_REVIEW.md for hashes, URLs, engineering debug exceptions and phone-test instructions. No runtime hardware success is claimed before the new image is tested.

## December 19 userdebug, lag and Bluetooth

New logs expose Chrome native app-zygote SIGABRT and 112137 connection retries, blocking process starts while Bluetooth AdapterService binding times out. Native capability-bound loop queries numbers absent from the actual 4.19 kernel; limit it via libcap runtime capability count (system/zygote ec5895e). Actual-loop host regression covers old/new kernel counts and retained sets. Add narrow SystemUI property/graphics reads and USB status traversal (e4e3d86). Build full enforcing userdebug OTA with rbe_auto. Hardware resolution pending retest. See USERDEBUG_LAG_BLUETOOTH_REVIEW.md.

Userdebug OTA built successfully via rbe_auto at 06:47:09 UTC, 43:18 duration, 54606 remote executions. Policy checks pass; real system image has rebuilt zygote executable/library and userdebug properties. Actual OTA boot/vendor_boot extracted and hash-verified, without permissive or eng-verbosity command-line overrides. Full OTA and matching-image ZIP checks pass; runtime Bluetooth/lag outcomes remain pending phone test. See USERDEBUG_LAG_BLUETOOTH_REVIEW.md for hashes and evidence limits.

## December 19 GApps user build and maintainer name

Enable the PenguinOS-provided GMS product inheritance and register penguin_spes-cp2a-user with an rbe_auto build entrypoint (de1731d). Set the existing Settings maintainer resource to Chosumoru X Sehraan through SpesSettingsOverlay (538d7ae). Sync the two base-manifest GApps/Pixel dependencies missing from the checkout. Base manifest unchanged; full build pending. See GAPPS_USER_BUILD.md.

GMS/Pixel dependency sync succeeded (0f51a54/b901073). First full GApps pass failed because stock lunch omitted AOSPA_BUILD after its barista failure, skipping kernel architecture/toolchain defaults and cascading into display header failures. User-aware local lunch wrapper 0e8bb54 corrects selection; incremental full RBE retry started 10:45 UTC. See GAPPS_USER_BUILD.md.

Corrected pass reached target-files image generation. Moved five obsolete root firmware symlinks produced by the original misconfigured graph out of generated output; restored board configuration already disables them. No firmware or source policy removed. Full RBE packaging retry follows.

GApps user full OTA succeeded via rbe_auto at 11:30:24 UTC, 33:52 final retry. ZIP integrity, actual-image user properties, zero permissive policy domains, GApps presence, maintainer RRO, partition limits, camera/zygote libraries and extracted payload boot/vendor_boot hashes verified. See GAPPS_USER_BUILD.md for artifact hashes and verification limits. Drive upload in progress; previous userdebug fallback retained on Drive.

GApps OTA and matching-image ZIP uploaded to Drive with SHA256 sidecars. Remote MD5 values match both local ZIPs; public links return HTTP 200 anonymously and expected filenames. Final downloads and checksums recorded in GAPPS_USER_BUILD.md. Prior userdebug fallback retained. All source commits remain local.

## GApps QS lag and recording review

Review dam-booted_log.txt and dam-postboot-logcat.txt. Restore stopped statsd, GPU backpressure and disable sensor QMI debug (common 125206b). Retain blur with a smaller device radius, gate unreliable screenrecord HEVC to AVC through a default-true shared SystemUI resource, fix selected-codec sizing, filter release hot-path verbose logs and add narrow functional SELinux accesses. See DAM_GAPPS_REVIEW.md for evidence, unsupported probes and unresolved device-test requirements. Full RBE user OTA validation pending.

GApps postboot-fix full OTA completed through rbe_auto at 15:29:56 UTC, 11:07 final retry. Fixed policy boundary and Silead label errors without bypasses. Final actual-image checks pass for zero permissive domains, user properties, statsd/sensor init, recorder/blur RRO, partition fit and extracted payload boot hashes. ZIP integrity passes. Runtime QS/AVC results require phone retest; see DAM_GAPPS_REVIEW.md for exact artifacts and remaining observations.

Postboot-fix OTA and matching boot-image ZIP uploaded to Drive with checksum sidecars. Both remote MD5 checks and anonymous public-link checks pass. Previous GApps/userdebug fallbacks retained. Downloads and SHA256 values recorded in DAM_GAPPS_REVIEW.md.

## December 20 screenlogs recording failure

New logs confirm AVC fallback active and successful MP4 finalization, then mapper BAD_VALUE rejects imported playback/thumbnail buffers. Correct hardware/qcom/display capacity validation from exact equality to sufficient allocation size, preserving format/handle checks and rejecting invalid/undersized allocations (9b91431). Actual production-body host regression passes. See SCREENLOGS_RECORDING_REVIEW.md. Full RBE OTA validation pending.

Mapper-fix GApps user OTA completed with rbe_auto at December 20 06:36:19 UTC, 06:34. Both 32-bit and 64-bit libraries verified inside vendor.img, capacity regression passes, enforcing policy retained, ZIP integrity and extracted boot hashes pass. Boot images unchanged; full OTA required. Upload and runtime phone validation pending. See SCREENLOGS_RECORDING_REVIEW.md.

Mapper-fix OTA uploaded with checksum sidecar. Remote MD5 and anonymous public-link verification pass. Download recorded in SCREENLOGS_RECORDING_REVIEW.md. Runtime recording/playback remains to test on the phone.

## Vanilla user with blur

Set device TARGET_DISABLES_GMS=true and TARGET_USES_BLUR=true before PenguinOS product inheritance. Keep the 60px blur RRO, maintainer and mapper/hardware fixes. Full vanilla user OTA through rbe_auto with installclean and archived previous deliverables; verification pending. See VANILLA_BLUR_USER_BUILD.md.

Both blur-enabled user OTAs completed with rbe_auto and passed actual-image content/property/policy checks, ZIP integrity and extracted boot partition hashes. Vanilla is free of GApps/microG; GApps includes Play Store, GSF and Play services. Both uploaded with checksum sidecars and public/remote hashes verified. User-authorized old-build cleanup follows, retaining the verified pair. See VANILLA_BLUR_USER_BUILD.md and cleanup report.

Cleanup complete: removed 27 previous local archive/checksum files and eight temporary folders, and trashed 14 older Drive files. Only the new vanilla/GApps blur OTA pair plus checksum sidecars remain in the dedicated Drive folder. New local independent archives retained. Cleanup manifest committed as BLUR_BUILD_CLEANUP_20261220.json.
