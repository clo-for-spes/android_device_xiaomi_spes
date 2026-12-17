# Review of after-initdiag logs

Inputs: /home/ubuntu/after-initdiag-pstore.zip and /home/ubuntu/after-initdiag-recovery.log.
Archive includes console-ramoops-0 (211781 bytes) and pmsg-ramoops-0 (628010 bytes). Decoded 3259 complete Android pmsg records without skipped bytes. Nontext event payloads are retained as decoded binary text, not interpreted as application messages.

## What changed

- Packaged diagnostic command line is active, including printk.devkmsg=on and permissive SELinux.
- First-stage init completes at 2.604908 seconds. /system, other required partitions and userdata mount. This attempt does not reproduce the previous first-stage fatal reboot.
- ueventd completes coldboot at 5.135448 seconds.
- APEX decompression makes progress through multiple packages. The final console record is at 10.380277 seconds while decompressing com.android.media.swcodec. There is no recorded panic, init fatal, orderly reboot or APEX activation error following it. Last record alone does not establish an APEX hang or culprit package.
- Recovery now reports slot A, consistent with an A/B OTA selecting the other slot. Fingerprint build timestamp is 1797532466, matching the diagnostic rebuild. This slot change alone is not a malfunction.
- The decoded pmsg includes older recovery/sideload sessions. Current normal-boot tail contains repeated sscrpcd RPC failures. No fatal native signal was identified. sscrpcd is a separate unresolved sensors/DSP issue, not proven to cause a reset.
- The last non-sscrpcd userspace warning says suspend-service has waited five seconds for bpf.progs_loaded. APEX activation has not completed in the captured interval, so this does not by itself establish a BPF loader failure.

## Confirmed PRNG service failure

At 3.454079 seconds prng_seeder reports Timed out opening hwrng /dev/hw_random, caused by No such file or directory. The current platform service starts on early-init, before coldboot has completed. Its source defaults --timeout-ms to zero, so it makes one open attempt, then parks forever. The kernel enables CONFIG_HW_RANDOM and CONFIG_HW_RANDOM_MSM_LEGACY, has a matching khaje RNG device-tree node, and the platform ueventd policy grants the seeder access to /dev/hw_random. These source facts support fixing the startup race, but do not demonstrate that the RNG actually works after coldboot on this phone.

Add a device system_ext init service override passing --timeout-ms 30000 --retry-interval-ms 100. Preserve the original hardware entropy source, UID, GID, socket and logging. The parser loads system_ext after system, so override takes effect before early-init actions run. No replacement software entropy, crypto bypass or permission broadening is introduced.

## Validation and limits

host_init_verifier accepts the added init service and git diff --check passes. Complete OTA rebuild succeeded as recorded below. Device test must confirm the seeder reaches Starting listen loop instead of hanging. This service fix is not a confirmed explanation for the phone reset. Captured logs still stop around ten seconds without a terminal crash or reboot reason. Longer pstore/serial/USB logs or persisted tombstones may be needed if the next attempt fails.

## Complete rebuild

Build exit 0 at 2026-12-17 19:25:25 UTC, duration 09:38, using rbe_auto and penguin_spes-cp2a-eng. Artifact out/target/product/spes/PenguinOS-spes-Android17-eng-prngfix-20261217.zip, size 1640670291 bytes. SHA256 `8dbad70dd7c071cbf5a9145b1155cd8ed818cf6fd573dc6662c36ce3dd27da41`. The new service in packaged target files matches the source. RBE reports one cache hit, 199.85 MB downloaded. Source fix commit 49b9bc3. No on-device boot success is claimed.

ZIP integrity check passed. Gofile confirmed matching upload size. Download https://gofile.io/d/e5THqzUd
