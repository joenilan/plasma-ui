#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source scripts/blood-env
mkdir -p build
out="$PWD/build/gallery"
if [[ ${1:-} == --rebuild ]]; then
    force=1
    shift
else
    force=0
fi
launch() {
    if [[ ${1:-} != --headless-* && -z ${DISPLAY:-} && -z ${WAYLAND_DISPLAY:-} ]]; then
        echo "Plasma UI needs a desktop session. DISPLAY and WAYLAND_DISPLAY are both unset." >&2
        exit 2
    fi
    if [[ ${PLASMA_BACKEND:-} == x11 ]]; then
        unset WAYLAND_DISPLAY
    fi
    echo "Opening Plasma UI ($out)" >&2
    local status=0
    "$out" "$@" || status=$?
    if (( status != 0 )); then
        echo "Plasma UI exited with status $status. Check the display and Vulkan driver." >&2
        if [[ -n ${DISPLAY:-} && -n ${WAYLAND_DISPLAY:-} ]]; then
            echo "To try XWayland, run PLASMA_BACKEND=x11 ./run.sh" >&2
        fi
    fi
    exit "$status"
}
if [[ ${1:-} == --accessible ]]; then
    shift
    out="$PWD/build/native/accessible"
    case ${1:-} in
        ""|--build|--test) ;;
        *) echo "Usage: $0 --accessible [--build|--test]" >&2; exit 2 ;;
    esac
    ./scripts/native/build accessible
    if [[ ${1:-} == --build ]]; then exit 0; fi
    if [[ ${1:-} == --test ]]; then exec ./scripts/native/atspi/check; fi
    launch
fi
# Use system wgpu-native when no private SDK is configured. The gallery
# wrapper also discovers PangoCairo headers for the typeset package.
export BLOOD_CC="${BLOOD_CC:-$PWD/scripts/wgpu-cc}"
if [[ -x $out && $force == 0 && ${1:-} != --test && ${1:-} != --build && $out -nt run.sh && $out -nt scripts/blood-env && $out -nt package.lock && $out -nt scripts/wgpu-cc &&
      -z $(find examples/gallery examples/launcher plasma linux/typeset linux/desktop workspace.blood \( -name '*.blood' -o -name '*.c' -o -name '*.inc' -o -name '*.py' \) -newer "$out" -print -quit) ]]; then
    launch "$@"
fi
src=$(plasma_sdk)
staging=$(mktemp -d)
trap 'rm -r -- "$staging"' EXIT
plasma_stage_gallery "$src" "$staging"
if [[ ${1:-} == --test ]]; then
    (cd "$staging" && blood --db "$PWD/.blood" test gallery)
else
    echo "Building Plasma UI with $(blood --version) ..." >&2
    (cd "$staging" && blood --db "$PWD/.blood" build launcher.main -o "$out")
    rm -r -- "$staging"
    trap - EXIT
    if [[ ${1:-} != --build ]]; then launch "$@"; fi
fi
