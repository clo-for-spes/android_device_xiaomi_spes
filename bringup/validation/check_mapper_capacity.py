#!/usr/bin/env python3
"""Exercise the production mapper capacity validator with real sparse-file FDs.
Only format/size calculation is stubbed; the validator body is read unchanged
from the current display source. Run from the Android source root.
"""
from pathlib import Path
import subprocess
import tempfile

source = Path('hardware/qcom/display/gralloc/gr_buf_mgr.cpp').read_text()
start = source.index('Error BufferManager::ValidateBufferSize(')
end = source.index('\nvoid BufferManager::RegisterHandleLocked', start)
validator = source[start:end]
preamble = r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fcntl.h>
#include <unistd.h>
enum class Error { NONE, BAD_BUFFER, BAD_VALUE };
struct private_handle_t { int fd; };
struct BufferInfo { uint64_t usage = 0; int format = 0; };
static unsigned int required_size = 4096;
static int calculation_status = 0;
int GetImplDefinedFormat(uint64_t, int format) { return format; }
int GetBufferSizeAndDimensions(BufferInfo, unsigned int* size,
                              unsigned int* w, unsigned int* h) {
  *size = required_size; *w = 64; *h = 64; return calculation_status;
}
class BufferManager {
 public:
  Error ValidateBufferSize(private_handle_t const*, BufferInfo);
};
'''
tests = r'''
int main() {
  char name[] = "/tmp/spes-mapper-capacity-XXXXXX";
  int fd = mkstemp(name); assert(fd >= 0); assert(unlink(name) == 0);
  private_handle_t handle{fd}; BufferManager manager; BufferInfo info{};
  auto check = [&](off_t allocation, Error expected) {
    assert(ftruncate(fd, allocation) == 0);
    assert(manager.ValidateBufferSize(&handle, info) == expected);
  };
  check(4096, Error::NONE);       // exact allocation
  check(8192, Error::NONE);       // codec/allocator padding: old code fails
  check(4095, Error::BAD_VALUE);  // undersized allocation stays rejected
  check(0, Error::BAD_VALUE);
  check(static_cast<off_t>(1ULL << 32), Error::NONE); // no uint32 truncation
  required_size = 0; check(8192, Error::BAD_VALUE);
  required_size = 4096; calculation_status = -1;
  check(8192, Error::BAD_BUFFER); // invalid format calculation stays rejected
  calculation_status = 0;
  private_handle_t invalid{-1};
  assert(manager.ValidateBufferSize(&invalid, info) == Error::BAD_VALUE);
  int pipefds[2]; assert(pipe(pipefds) == 0);
  private_handle_t nonseekable{pipefds[0]};
  assert(manager.ValidateBufferSize(&nonseekable, info) == Error::BAD_VALUE);
  close(pipefds[0]); close(pipefds[1]); close(fd);
  puts("PASS: mapper capacity exact/padded/undersized/zero/large/invalid cases");
}
'''
with tempfile.TemporaryDirectory(prefix='spes-mapper-validation-') as tmp:
    cpp = Path(tmp) / 'check.cpp'
    binary = Path(tmp) / 'check'
    cpp.write_text(preamble + validator + tests)
    subprocess.run(['c++', '-std=c++17', '-Wall', '-Wextra', '-Werror',
                    str(cpp), '-o', str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
