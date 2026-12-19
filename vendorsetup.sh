# SPDX-License-Identifier: Apache-2.0
# PenguinOS lunch calls barista before product selection, even for local products.
# For this explicit manifest the projects are already managed by repo sync.
if [[ -n $BASH_VERSION && -f .repo/local_manifests/spes.xml ]] &&
    declare -F _lunch_meat >/dev/null && declare -F lunch >/dev/null &&
    [[ $(declare -f lunch) == *barista.py* ]]; then
    eval "$(declare -f lunch | sed '1s/^lunch /_spes_original_lunch /')"
    function lunch() {
        if [[ $# == 1 && ( $1 == penguin_spes-cp2a-user || $1 == penguin_spes-cp2a-userdebug || $1 == penguin_spes-cp2a-eng ) ]] ||
           [[ $# == 3 && $1 == penguin_spes && $2 == cp2a && ( $3 == user || $3 == userdebug || $3 == eng ) ]]; then
            local spes_variant
            if [[ $# == 1 ]]; then
                spes_variant=${1##*-}
            else
                spes_variant=$3
            fi
            export AOSPA_BUILD=spes
            _lunch_meat penguin_spes cp2a "$spes_variant" || return $?
            _lunch_store_leftovers penguin_spes cp2a "$spes_variant"
        else
            _spes_original_lunch "$@"
        fi
    }
fi
