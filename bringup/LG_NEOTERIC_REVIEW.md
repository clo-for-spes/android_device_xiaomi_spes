# LG neoteric kernel comparison

Reference commit 9862422d13e156feb3836794ad6e0580a7b752b6. The kernel Makefile reports Linux 4.19.325.

| Area | Same as LG aospa |
|---|---|
| kernel/bpf | True |
| net/bpf | True |
| include/uapi/linux/bpf.h | True |
| include/linux/bpf.h | True |
| net/core/filter.c | True |
| net/core/sock_map.c | True |
| arch/arm64/net/bpf_jit_comp.c | True |

The BPF directories and these interfaces contain the same content in both branches. The 41 changed paths between branch tips cover other areas including LG GPU/USB drivers, filesystem root-hiding support, ION headers, build scripts and scheduler handling. They have not been imported into spes.

The LG kernel contains BPF_LINK_CREATE, ring buffers, DEVMAP_HASH and SK_LOOKUP interfaces absent from the current spes kernel. Moving only the product kernel-version override would select kernel operations that the spes kernel does not implement.

The current spes candidate keeps real kernel detection and explicitly selects the older networking path. Its host tests passed. Android compilation and on-device verification are still blocked by source availability.
