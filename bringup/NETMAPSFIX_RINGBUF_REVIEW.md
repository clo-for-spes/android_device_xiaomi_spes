# Network map fix phone test: native local-network event reader abort

Inputs /home/ubuntu/netmapsfix-kernel.txt, netmapsfix-logcat.txt, netmapsfix-processes.txt and netmapsfix-properties.txt. Preserved under boot-evidence-netmapsfix.

## Confirmed outcome

The earlier missing local_net_access_map Java crash is absent. BPF loader completes and bpf.progs_loaded=1; APEX status is ready. System server progresses through NetworkStatsService and reaches ConnectivityServiceInitializer. It then receives SIGABRT twice in this retained log, at 20:21:18.251 and 20:22:36.250, in different system_server processes.

Native backtraces identify LocalNetEventHandler::GetRingbuf, nativeGetLocalNetAccessRingbufFd and LocalNetEventListener construction. Log explicitly says BpfRingbuf init failed: failed to retrieve ringbuffer at /sys/fs/bpf/netd_shared/map_netd_local_net_note_op_ringbuf: No such file or directory. The reader aborts rather than returning a Java error. Repeated system-server restart leaves the boot animation running.

The map producer correctly applies the 5.10 minimum recorded by DEFINE_BPF_RINGBUF_EXT, so no ring-buffer map is created on the 4.19 kernel. ConnectivityService creates LocalNetEventListener on Android B+; its constructor eagerly requests the native ring-buffer FD. These two assumptions are incompatible in the current legacy program setup.

## Scope and limitations

The cp2a source explicitly enables the access_local_network_permission_enabled feature read-only. Suppressing this listener or silently ignoring ring-buffer absence would not establish permission support. The earlier map-selection change repairs the configuration-schema crash, but does not implement Android 17 local-network program behavior on the legacy kernel. This test confirms that remaining gap. It is not SELinux blocking a present map: ENOENT corresponds to a map excluded by explicit kernel requirements, and the build is permissive.

The old Android V networking compatibility path is therefore a partial bring-up path, not a finished Android 17 networking port. A complete solution must align kernel capabilities, producer BPF program variants, and userspace event consumption/permission behavior. A kernel ring-buffer backport alone is not proof that all modern networking programs or their SK_STORAGE/helper requirements work. Do not spoof uname or map kernel requirements to force unsupported program loading. Do not disable local-network protections without explicitly treating it as a feature limitation.

## Current work status

No further source workaround, new build or upload was made from this capture. Confirmed blocking stack is preserved for the next kernel/networking compatibility work. Current OTA remains unable to finish boot on the phone. Need broader port and device verification before claiming a working ROM. Existing logged sensor/DSP, GPS and optional BPF problems remain separate hardware/feature validation items.
