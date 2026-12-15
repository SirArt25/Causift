#!/bin/sh
set -eu

case "$#:${1-}" in
    0:|1:--invalid) ;;
    *)
        echo "Usage: sh examples/ci_diff.sh [--invalid]" >&2
        exit 2
        ;;
esac

compare() {
    # Only diff has an expected nonzero status. Keep set -e for everything else.
    status=0
    causift diff "$1" "$2" || status=$?
    case "$status" in
        0) echo "Recorded evidence matches." ;;
        1) echo "Recorded evidence differs." ;;
        *) exit "$status" ;;
    esac
}

work=$(mktemp -d "${TMPDIR:-/tmp}/causift.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT

script=examples/first_investigation.py
causift record -o "$work/before.json" --flag CAUSIFT_EXAMPLE_REQUIRE_LABEL=0 "$script"
causift record -o "$work/control.json" --flag CAUSIFT_EXAMPLE_REQUIRE_LABEL=0 "$script"
causift record -o "$work/after.json" --flag CAUSIFT_EXAMPLE_REQUIRE_LABEL=1 "$script"

compare "$work/before.json" "$work/control.json"
compare "$work/before.json" "$work/after.json"

if [ "${1-}" = "--invalid" ]; then
    printf '%s\n' '{}' > "$work/invalid.json"
    compare "$work/before.json" "$work/invalid.json"
fi
