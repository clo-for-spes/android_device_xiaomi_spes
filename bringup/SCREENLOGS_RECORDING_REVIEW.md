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
