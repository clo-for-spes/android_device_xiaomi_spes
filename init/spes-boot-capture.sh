#!/system/bin/sh
# Bounded diagnostics only. Never read encryption or signing key files.
export PATH=/system/bin:/system/xbin
umask 077

say() {
    printf '<6>spes_boot_capture: %s\n' "$*" > /dev/kmsg
}

attempt=0
while ! grep -q ' /metadata ' /proc/mounts; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 60 ]; then
        say 'metadata did not mount; recorder stopped'
        exit 1
    fi
    sleep 1
done

# Do not consume space needed by vold, checkpoints or OTA metadata.
set -- $(stat -f -c '%a %S' /metadata)
if [ "$#" -ne 2 ] || [ "$(( $1 * $2 ))" -lt 4194304 ]; then
    say 'less than 4 MiB free on metadata; recorder stopped'
    exit 1
fi

capture_dir=/metadata/spes-boot-debug
mkdir -p "$capture_dir" || exit 1
chmod 0700 "$capture_dir"
# Reuse only this recorder's known output files on the next Android attempt.
rm -f "$capture_dir/logcat.txt" "$capture_dir/logcat.txt.1" "$capture_dir/logcat.txt.2"
cat /proc/sys/kernel/random/boot_id > "$capture_dir/boot-id.txt"
cat /proc/cmdline > "$capture_dir/cmdline.txt"
getprop ro.build.fingerprint > "$capture_dir/fingerprint.txt"
sync

# Three files of at most about 256 KiB each, plus one kernel snapshot.
(
    logger_wait=0
    while [ "$(getprop init.svc.logd)" != running ]; do
        logger_wait=$((logger_wait + 1))
        [ "$logger_wait" -lt 60 ] || exit 1
        sleep 1
    done
    # Allow the newly started daemon to finish bringing up its reader socket.
    sleep 1
    exec logcat -b all -v threadtime -f "$capture_dir/logcat.txt" -r 256 -n 2
) &
logcat_pid=$!
trap 'kill "$logcat_pid" 2>/dev/null' EXIT
say "recorder started in $capture_dir"

sample=0
while [ "$sample" -lt 300 ]; do
    if [ "$((sample % 5))" -eq 0 ]; then
        # fsync the captured files without globally syncing Android's userdata.
        dmesg -s 1048576 | dd of="$capture_dir/kernel.txt" bs=65536 conv=fsync 2>/dev/null
    fi
    {
            cat /proc/uptime
            for prop in apexd.status odsign.key.done odsign.verification.done bpf.progs_loaded sys.boot_completed init.svc.prng_seeder init.svc.odsign init.svc.keystore2; do
                printf '%s=%s\n' "$prop" "$(getprop "$prop")"
            done
            ls -l /dev/hw_random
            ps -A -T -o PID,TID,USER,STAT,NAME,WCHAN
            for pid in $(pidof odsign keystore2 prng_seeder qseecomd android.hardware.keymaster@4.1-service-qti android.hardware.keymaster@4.0-service-qti); do
                for task in /proc/"$pid"/task/*; do
                    printf '\n--- %s ---\n' "$task"
                    cat "$task/comm" "$task/wchan" "$task/stack" 2>/dev/null
                done
            done
    } 2>&1 | dd of="$capture_dir/state.txt" bs=65536 conv=fsync 2>/dev/null
    if [ "$(getprop sys.boot_completed)" = 1 ]; then
        say 'boot completed; recorder stopped'
        exit 0
    fi
    sleep 1
    sample=$((sample + 1))
done
say 'five minute recording window ended'
