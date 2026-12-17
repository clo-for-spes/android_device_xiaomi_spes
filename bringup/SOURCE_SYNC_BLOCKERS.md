# Source restoration and build status

The prior successful Android checkout is no longer available at /home/ubuntu/build-here. A new checkout was initialized in /home/ubuntu/sehraan-build-here using the unchanged PenguinOS celerity manifest and the published spes local manifest.

Direct CLO source requests returned HTTP 403, HTTP 429 or timed out. The final direct git probe for the required Clang branch failed because the transfer stayed below 1000 bytes per second for 15 seconds. CodeLinaro GitHub mirrors were configured through checkout-local Git URL rewrites. These rewrites retain each manifest-pinned source revision and do not edit the base manifest.

Some mirror repositories do not have refs/heads/ks-aosp.lnx.17.0.r1-rel. The sync log records failures for Clang, clang-tools, android-emulator and Car. NpuManager also reported a missing pinned object. The required Clang snapshot is 1f6ff1fcdbe4d387047042aee71680f21b4b7916. The mirror API could not resolve that commit, and Google's corresponding upstream endpoint did not contain it. Substituting a different snapshot has not been attempted because its compatibility with this platform build is unverified.

The first eng build invocation ran rbe_auto successfully, then failed before compilation because the incomplete checkout lacked vendor setup, one-true-awk and Go. Subsequent prioritized sync restored vendor setup and Go. one-true-awk and the manifest-pinned compiler remain unavailable at the time of this record. No eng OTA ZIP has been produced, and no boot test has been performed with the new source fixes.

Logs are spes-sync.log, spes-sync-retry.log, spes-sync-mirror.log and spes-eng-build.log. The decoded userspace log is pmsg-decoded.txt. Source patches are in bootfix-patches. build-spes-eng.sh selects rbe_auto and penguin_spes-cp2a-eng without allowing missing dependencies or disabling VINTF checks.
