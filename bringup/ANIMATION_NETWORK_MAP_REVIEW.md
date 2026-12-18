# Boot animation crash analysis

Inputs are eight user-provided files under /home/ubuntu: animation-kernel.txt, animation-logcat.txt, animation-properties.txt, animation-processes.txt, dmesg_g.txt, logcat_live.txt, logcat_g.txt and ps_g.txt. Preserved under boot-evidence-animation. These include distinct normal-boot sessions and timestamps, not a single chronological stream.

## Confirmed progress and failure

BPF loader succeeds with health filter and bpf.progs_loaded=1. The phone reaches boot animation. Live log shows repeated fatal system_server startup failures in NetworkStatsServiceInitializer, with IllegalStateException Cannot open local_net_access map, caused by nativeBpfFdGet ENOENT. Repeated system-server restarts explain why animation can continue without boot completion.

NetBpfLoad debug logs explicitly skip local_net_access_map and other Android 16/17 configuration maps because API 3500 is below their minimum 3600. Our legacy opt-in compatibility wrapper selected API 3500 to retain kernel-4.19-compatible networking programs, but the same API also selected maps. Java services use real Android 17 SDK and require these maps during initialization. Earlier interpretation of an incomplete trace as a possible signing stall is superseded: signing completes and this is a later failure.

## Correction

In packages/modules/Connectivity/bpf/loader/NetBpfLoad.cpp use get_platform_api_level_full() for map API selection in both createMaps and prepareLoadMaps. Keep the existing kernel-version range and map-type checks. In particular ring buffers and SK_STORAGE retain their existing 5.10 minimum metadata. Keep the compatibility API for program selection and retain all critical failures. No fake bpf.progs_loaded, missing-map fallback or Java exception suppression.

This repairs a producer/consumer map-schema mismatch. It does not establish full Android 17 local-network permission enforcement on the older networking program path; that functionality and other hardware must be tested separately. Do not represent a successful boot as full hardware or policy validation.

## Validation

Source checks cover both map paths, their retained kernel bounds and unchanged program gates. Selection boundary checks cover platform 35/37 and kernel 4.19/5.10 for ordinary and kernel-gated maps. git diff --check passes. Full compilation succeeded as recorded below; phone validation pending.

## Full build result

Complete penguin_spes-cp2a-eng otapackage succeeded using rbe_auto at 2026-12-18 08:27:55 UTC, exit 0, duration 07:49. RBE reports 257.78 MB downloaded, 59.12 MB uploaded, one cache hit and four remote executions. Updated Tethering APEX passed host verifier, linker configuration and apex SELinux checks. ZIP integrity passed. Source Connectivity commit 300570c12d, branch spes-legacy-networking.

OTA out/target/product/spes/PenguinOS-spes-Android17-eng-netmapsfix-20261218.zip, 1640706505 bytes. SHA256 `7a13523ef34e37a7f7e1055d5c6c7236adb6e778bc8b173fe88659f24600f27a`. Per-attempt log spes-netmapsfix-build.log. Persistent diagnostics and both earlier BPF fixes remain included. No phone boot or full local-network policy validation is claimed before testing.

Filebin upload checksum verified: https://filebin.net/j4arwt2sh12tx730/PenguinOS-spes-Android17-eng-netmapsfix-20261218.zip
