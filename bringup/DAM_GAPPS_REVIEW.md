# December 19 GApps postboot review

Inputs /home/ubuntu/dam-booted_log.txt (51605 lines) and
/home/ubuntu/dam-postboot-logcat.txt (20140 lines). They overlap; counts must
not be added as separate events. Early June timestamps precede time sync.

## Findings and changes

Old init.bengal.perf.rc explicitly stopped statsd on vendor.post_boot.parsed.
The booted log shows 826 one-second waits for stats across three clients;
keep the service active instead of suppressing failures. Restore the Android
SurfaceFlinger default GPU backpressure setting to avoid CPU/GPU work running
ahead during shade composition. Disable the explicit SSC QMI debug switch.

Keep background blur enabled. Device RRO caps shade/content/window blur at
60px rather than 150px. This is a bounded performance tradeoff requiring
visual/frametime testing, not a measured claim that all jank is resolved.
User product log filters retain warnings/errors for the hot recents/window
shell and LOWI tags; AdbDebuggingManager retains info and above. Do not raise
global log minimum or hide errors. An init load_persist_props_action also clears the old SSC QMI debug
value after persistent properties load, so existing userdata gets the fix.
Qualcomm already allows vendor_init to set vendor_sensors_prop.

Recording began at 17:51:30 with OMX.qcom.video.encoder.hevc, then wrote 4788
frames into a 141792688-byte MP4. Thumbnail creation fails at 17:53:26 and
subsequent HEVC playback/decoder sessions fail. Therefore this is not zero
recording output. This device now opts out of HEVC in SystemUI and uses AVC;
other apps retain HEVC codecs. Add default-true SystemUI resource and
false device RRO. Gate both preference UI and recorder entrypoints, including
existing saved HEVC prefs. Correct the recorder sizing query to use the
selected MIME, previously always AVC. Cap recording at 30 fps and AVC level 4.1, matching the published
1080p30 codec performance point rather than the default level 4.2.
AVC output needs phone verification.
These recorder hooks require frameworks/base changes because the recorder is
shared framework SystemUI source; device resources alone had no HEVC gate.

Repair narrow functional reads shown in logs: mediaserver display/GPP props,
codec-list generator video props, SystemUI public UVC capability, SettingsLib
property, fingerprint wakeup counter reads by system_suspend, lights sysfs
symlink read, fingerprint RTC traversal, Adreno firmware directory traversal,
Silead data directory creation and native-zygote reopening its own memfds.
Retain enforcing, neverallow/VINTF tests and app sandbox boundaries.

## Evidence limits and other observations

No new Java fatal exception or ANR appears in these files. One init child
PID 5401 abort at 16:16:05 has no abort message/backtrace; do not guess a
root cause or authorize crash_dump to ptrace PID 1. The phone remains booted.

275 waits each for Qualcomm AIDL GNSS and Snapdragon services remain to
investigate. Device GNSS is HIDL; do not add invented service declarations
or disable working GNSS. Existing legacy GNSS APK replacement remains intact.
Power HAL unsupported LLCC bandwidth resource and request-flood reports need
resource/hint matching; do not alias different-unit CPU DDR nodes blindly.
No blanket diagnostic-device access or permissive policy is added.

ADB trade-in JDWP connect denials, Chrome block-device traversal and isolated
sandbox attempts to change host-app data metadata retain their boundaries.
Unsupported optional diagnostic services remain denied. Attestation
unsupported-ID errors do not justify ID spoofing or weakening key security.
Boot/data/camera hardware functions must be tested on the actual phone.

Build the full GApps user OTA through rbe_auto and record policy/build errors
and final checks below. Previous known build remains on Drive.

Source review caught that mediacodeclist_generator is Android platform-private.
Export only a device codec-reader attribute in system_ext public policy and
bind the concrete domain privately; vendor rules use the role attribute.
This preserves the existing old-vendor/platform policy boundary.

First Ninja pass found vendor_sys_gpp_prop is Qualcomm system_ext-private,
not vendor-visible. Move that single mediaserver property rule into device
system_ext private policy; keep vendor_display_prop and the exported codec
reader in vendor policy. Other compilation continues under -k40 before
incremental full RBE retry. No duplicate property declaration added.

Neverallow checks correctly reject vendor_init creating a directory with the
legacy core-data fingerprint label. The /data/vendor/silead path was wrongly
labeled vendor_fingerprint_data_file; change it to fingerprint_vendor_data_file
like adjacent /data/vendor/fpc and goodix, with 0770 system/system mode.
Remove the attempted init allow instead of bypassing neverallows. Persist
and legacy core-data paths keep their existing labels.

Second policy pass confirms the GPP and fingerprint neverallow fixes. Vendor
compilation also requires system_suspend to cross the Android 17 private
domain boundary through a system_ext-public reader role; bind it privately
and use that role for readonly fingerprint wakeup statistics. No private
platform type is added to vendor policy.

## Successful full OTA and verification

Final full otapackage through rbe_auto completed with exit 0 at December 19
15:29:56 UTC, 11:07 final retry. Its RBE transfer was 199.85 MB down with
one cache hit; the initial compilation pass used 13 remote executions and
8 cache hits (741.24 MB down, 257.57 MB up). Aggregate log is
spes-gapps-user-build.log; final attempt console is
/tmp/spes-dam-final-console.log. Prior compiler/policy failures were fixed
at their source boundaries as documented above, with checks retained.

ZIP integrity, policy/neverallow/APEX checks and image generation pass.
Actual vendor filesystem precompiled policy has zero permissive domains.
Actual system image reports user, ro.secure=1, ro.debuggable=0 and the new
per-tag log levels. Actual vendor init no longer stops statsd and clears
persisted SSC QMI debug mode. Actual SystemUI RRO matches installed output,
with HEVC false, max 30 fps, AVC level 4.1 and 60px shade/content/window blur.
Settings maintainer remains Chosumoru X Sehraan. Dynamic images total
6641864704 bytes, within the 9122611200-byte group.

Extracted OTA boot and vendor_boot operation/partition SHA256 values pass
and both match target-files IMAGES byte for byte. Boot remains known
Linux 4.19.325-vauxite kernel #3, Dec 18 16:13:40 UTC, Clang 14.0.7, and
the extracted kernel matches build output. Vendor boot has exactly one
qcom fstab selector and no permissive SELinux/debug verbosity overrides.

boot.img 134217728 bytes
SHA256 63d853c5f837106d7009cab138ca1f5f2c7ea1275b774506b236b276a43c08f2
vendor_boot.img 100663296 bytes
SHA256 3bfcb6f7419bc005c16f295b5631f19bff144ab1d4652fa2af01ea8b84dcc129

PenguinOS-spes-Android17-GApps-user-postbootfix-20261219.zip
2588059541 bytes
SHA256 da5e1d3e23b4bb982b4569d4f8a0c5dc886bef3a0ff410bb3feb36c7b51618a5

PenguinOS-spes-GApps-user-postbootfix-images-20261219.zip
41283197 bytes
SHA256 1303fab3f6b2b9fead975e7ad43b65418773028b86b9d654a673fe6f04db6bd4

Image ZIP integrity passes; boot.img and vendor_boot.img are at top level,
with FLASH.txt and SHA256SUMS.txt. Install the complete OTA; boot images
alone do not install the changed framework/vendor partitions. Recovery is
included in boot. Existing userdata need not be erased for these fixes.

Archived OTAs are independent files, not hard links to mutable build output.
Restored the previous GApps user OTA from its unchanged Drive copy and
verified its original SHA256 55481f96db46ea5947ae0e6a3a9cc7bf0cc1fcdb54f3dfb2af3669e59edf00f6.
Previous userdebug and GApps builds remain on Drive as fallbacks.

Runtime QS frametimes and AVC recording/playback are not claimed verified
before phone testing. HEVC is a device-local recorder compatibility fallback,
not a claimed repair of the HEVC codec. Unsupported service probes and the
unexplained isolated init-child abort remain observations, not invented fixes.
Repository test signing keys remain in use. All source changes committed
locally; no base manifest edits or upstream push.

## Public downloads

PenguinOS-spes-Android17-GApps-user-postbootfix-20261219.zip
https://drive.google.com/file/d/1RuZgO51Q47bpKGRgaXu-888hFR2_qw66/view

PenguinOS-spes-GApps-user-postbootfix-images-20261219.zip
https://drive.google.com/file/d/1Ik5OWkkDO22TTkDztTvCCygA2349EtOg/view

Both ZIPs and SHA256 sidecars uploaded with rclone. Remote MD5 values
match local files; public links return HTTP 200 anonymously with expected
filenames. The new OTA is independent from prior fallback archives.
