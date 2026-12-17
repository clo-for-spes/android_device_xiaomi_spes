# After-prngfix boot evidence

Inputs /home/ubuntu/after-prngfix-pstore.zip and /home/ubuntu/after-prngfix-recovery.log. Extracted console-ramoops-0 (232828 bytes), pmsg-ramoops-0 (1139297 bytes), and decoded 5364 complete pmsg records without skipped bytes. The decoded file also contains multiline historical recovery sessions, so text line numbers are not record numbers.

## Confirmed progress

- Diagnostic PRNG service override is parsed at 2.994737 seconds and prng_seeder starts at 3.452224 seconds.
- ueventd coldboot completes at 5.160220 seconds.
- No immediate prng_seeder missing-hardware-RNG failure appears. Neither Starting listen loop nor timeout exhaustion appears. Capture ends before the configured 30-second retry window; successful entropy service operation is therefore not yet established.
- APEXd activates 40 packages and marks activated at 12.334216 seconds. Missing /sys/class/block/sda/mq/0/nr_tags warnings do not prevent activation.
- keystore.module_hash.sent is satisfied in 6ms, user-zero initialization succeeds, classpath derivation succeeds, and art_boot exits with status zero.
- odsign starts at 12.862910 seconds. Last kernel console record is at 12.889699 seconds.
- Last useful non-sensors userspace messages show odsign creating an HMAC key, then attempting to create a new keystore signing key. Corresponding source KeystoreKey::createKey performs an RSA generateKey request through keystore. No returned error, success, fatal signal or panic is captured.
- Init starts odsign then waits for odsign.key.done in system/core/rootdir/init.rc. This completion is not in the capture. Signing/key-generation is the next unresolved stage, not a proven reset cause.
- Last pmsg records are sensor RPC retries. Those failures remain unresolved, but are not evidence that sensors reset the device.
- Recovery fingerprint timestamp 1797534947 matches the PRNG-fix build and slot suffix is _b, consistent with the latest A/B install. Recovery itself contains no recorded normal-boot failure reason.

## Limits and next evidence

No terminal reboot request, kernel panic, native fatal signal, netbpfload failure or watchdog bark is recorded in these files. The captured interval is only about thirteen seconds and cannot establish the cause of a reset reported later. Do not disable odsign, fake odsign.key.done, bypass encryption, replace hardware entropy with software input or wipe data on this evidence.

Collect persisted /data/tombstones, /data/anr and the specific /data/misc/odsign/metrics directory from recovery if accessible. Do not collect the entire /data/misc/odsign directory, which also holds signing material. Missing files are useful absence reports, not instructions to create them. A longer live normal-boot log would be needed to establish a persistent wait or later crash if no persisted diagnostics exist.

No runtime source changes or new rebuild were made solely from this capture. Earlier builds remain diagnostic, with boot success unverified.
