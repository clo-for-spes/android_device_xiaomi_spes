# After BPF-fix capture, December 18

Inputs /home/ubuntu/after-bpffix-debug.zip and /home/ubuntu/after-bpffix-pstore.zip. Extracted under boot-evidence-after-bpffix. Archives are readable and contain the recorder and both pstore streams. Pmsg decodes as 1280 complete records with no skipped or trailing bytes.

## Findings

- Fresh recorder boot ID 0c6cdc86-fd07-4ef7-baaa-ea43bf459711, normal-boot slot _a.
- Recorder state is saved at uptime 5.85 seconds. apexd.status is not yet set in that snapshot; odsign has not started, BPF has not run, and boot_completed is unset.
- Hardware RNG device exists with expected prng_seeder ownership. No PRNG setup failure appears in the retained interval.
- Later console messages show apexd starting and decompressing com.android.permission and com.android.bt. The final kernel record is at 6.781846 seconds, during battery driver retry logging.
- No BpfLoader-rs execution, minimum-version skip message, bpfloader SIGABRT, bpfloader-failed reboot, native fatal, kernel panic or orderly reboot appears in this capture.
- The old confirmed failure was at 13.77 seconds. This attempt stops approximately seven seconds before that stage, so it cannot confirm either success or failure of the version-gate fix.
- No terminal reason is available to distinguish an abrupt reset, hang with loss of logging, or interrupted normal-boot attempt. The battery and sensor RPC errors alone do not identify the reset cause.
- The fingerprint still contains timestamp 1797538870. The newly built BPF-fix target-files SYSTEM/build.prop also retains ro.build.date.utc=1797538870 because this was an incremental Rust binary rebuild. That timestamp does not establish an old or mismatched installation. Verify actual bpfloader behavior once reached rather than treating unchanged build metadata as proof of a wrong image.

## Next evidence

Use one controlled normal-boot attempt from fastboot, without pressing buttons while it remains powered on. Allow up to five minutes if it stays powered on. If it returns to fastboot by itself, record elapsed time, then enter recovery. Capture recovery dmesg immediately, before lengthy pulls, and retrieve the metadata recorder and pstore. This will distinguish the user-observed reset timing from the retained trace duration and preserve more early recovery reset information. Do not erase data, metadata, switch slots indiscriminately or disable additional boot checks.

The previous BPF root cause and source correction remain valid, but this phone capture has not exercised the corrected code path. No further runtime changes or new OTA were made solely from this short trace.
