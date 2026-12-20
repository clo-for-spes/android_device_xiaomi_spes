#!/bin/bash
set -o pipefail
cd -- "$(dirname -- "$0")/../../../.." || exit 1
unset ALLOW_MISSING_DEPENDENCIES
export LC_ALL=C.UTF-8
export SOONG_NINJA=ninja
exec > >(tee -a spes-vanilla-user-build.log) 2>&1
printf '\n=== spes vanilla user build %s ===\n' "$(date -u)"
source "$HOME/.rbe/rbe-auto.sh" || exit 1
rbe_auto "$PWD" || exit 1
export TARGET_DISABLES_GMS=true
lunch penguin_spes-cp2a-user || exit 1
if [[ ${SPES_INSTALLCLEAN:-1} == 1 ]]; then
    m installclean || exit 1
fi
m -j24 -k40 otapackage
status=$?
printf '\nBuild exit %s at %s\n' "$status" "$(date -u)"
exit "$status"
