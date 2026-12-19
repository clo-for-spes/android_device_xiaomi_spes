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
