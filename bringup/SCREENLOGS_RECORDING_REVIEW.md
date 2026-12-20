# December 20 screen recording log review

Input /home/ubuntu/screenlogs.txt. Recording at 11:44:27 uses the AVC encoder
and 864x1920/30 fps configuration despite the service context retaining
hevc=true. That confirms the device recorder gate is active. The prior
HEVC-only hypothesis was insufficient: AVC also fails local playback.

The writer encodes 1057 frames and finalizes a 29670309-byte MP4 with status
0 at 11:44:52. No recording-related SELinux denial appears at this event.
Thumbnail creation then fails and preview repeatedly logs
GraphicBufferMapper validateBufferSize failed: 3 followed by GraphicBuffer
unflatten/registerBuffer and Surface dequeueBuffer failures.

Mapper HIDL error 3 is BAD_VALUE, not BAD_BUFFER. In the selected source,
BufferManager::ValidateBufferSize returns BAD_VALUE only when calculated
size differs from the DMA-BUF FD allocation length. Handle validity and
import checks produce a different error. Thus the log identifies a capacity
mismatch at the mapper, not an encoder start failure. Exact sizes are absent.

The existing allocator accepts an explicit larger bufferSize, and mapper
3.0 IMapper.hal requires at least sufficient allocation capacity. An exact
size equality rejects valid padded allocations. Display commit 9b91431
uses a signed lseek result, rejects failed/nonseekable descriptors and zero
calculated sizes, and requires allocation capacity >= required image bytes.
The format calculation, native-handle validation and imported-buffer checks
remain intact. It does not bypass validation or accept undersized buffers.
This must live in the selected hardware/qcom/display repository because it
owns both mapper versions and allocation sizing; no device flag repairs it.

validation/check_mapper_capacity.py extracts the actual production validator
body into a host harness, mocking only format-size calculation, and tests
real file descriptors for exact, padded, undersized, zero, >4GiB, invalid
format, invalid FD and nonseekable FD cases. All pass. The padded case fails
with the original exact-size check. This verifies capacity semantics, not
physical codec playback. Hardware validation remains required.

One old init-child abort is present in the retained crash buffer, unrelated
to the recording timestamp. The unrelated Chrome sandbox denials remain
unchanged. Optional OMX extension warnings are not treated as fatal errors
when codec setup/encoding proceeds.

Full GApps user OTA rebuild with rbe_auto follows. Retain existing verified
artifacts on Drive. Do not ship just boot images for a mapper-library fix.

## Build and verification result

Full GApps user otapackage completed through rbe_auto at 2026-12-20
06:36:19 UTC, exit 0, 06:34 duration. RBE reported 199.85 MB down, one
cache hit and two local fallbacks. Both ARM32 and ARM64 gralloc source
variants compile; actual vendor.img lib/libgralloccore.so and
lib64/libgralloccore.so match the rebuilt installed outputs byte for byte.
32-bit SHA256 1695ec6f2d0d0f08f195c1c31b267ebfe5eedd9c7272b85a64b298e4e7975070
64-bit SHA256 2b9b183324eaac88e5649b06b71469ee64289f9b244bf616d9b1f5214e88d42c

Final compiled policy has zero permissive domains. No policy or base manifest
change is needed for this fix. Actual validator host regression passes again
after build. OTA ZIP integrity passes. Extracted boot/vendor_boot operation
and partition SHA256 checks pass and match target-files images. They are
unchanged from the previous postboot-fix build, so no duplicate image ZIP is
needed. Install the complete new OTA for the changed vendor libraries.

boot.img 134217728 bytes SHA256
63d853c5f837106d7009cab138ca1f5f2c7ea1275b774506b236b276a43c08f2
vendor_boot.img 100663296 bytes SHA256
3bfcb6f7419bc005c16f295b5631f19bff144ab1d4652fa2af01ea8b84dcc129

PenguinOS-spes-Android17-GApps-user-mapperfix-20261220.zip
2588059813 bytes
SHA256 74268e4f3e1d832ecfb73d49c23188e942f109710354bc3352b67a653e87285d

Build log spes-gapps-user-build.log; final console
/tmp/spes-screenrecord-build-console.log. Source commits are local.
The logged mismatch lacks required/actual byte counts; capacity acceptance
is corrected according to the mapper contract, but this does not establish
that every recording frame or decoder path is fixed before phone testing.
Previous fallback builds remain on Drive. Upload/checksum/public-link checks passed.

## Download

https://drive.google.com/file/d/13l_ZrtdSOlFRwBwLh8eKkf18bhdlABn4/view

Full OTA and SHA256 sidecar uploaded through rclone. Drive MD5 matches the
local archived OTA; anonymous Drive GET returns HTTP 200 with the expected
filename. Install the full OTA, then test a short recording and local playback.
