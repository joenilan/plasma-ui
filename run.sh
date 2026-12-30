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
desktop=0
launcher=main
if [[ ${1:-} == --panes ]]; then
    out="$PWD/build/panes-gallery"
    launcher=panes
    desktop=1
    shift
elif [[ ${1:-} == --desktop ]]; then
    out="$PWD/build/desktop-gallery"
    desktop=1
    shift
fi
launch() {
    if [[ ${1:-} != --headless-* && -z ${DISPLAY:-} && -z ${WAYLAND_DISPLAY:-} ]]; then
        echo "Plasma UI for Blood needs a desktop session. DISPLAY and WAYLAND_DISPLAY are both unset." >&2
        exit 2
    fi
    if [[ ${PLASMA_BACKEND:-} == x11 ]]; then
        unset WAYLAND_DISPLAY
    fi
    echo "Opening Plasma UI for Blood ($out)" >&2
    local status=0
    "$out" "$@" || status=$?
    if (( status != 0 )); then
        echo "Plasma UI for Blood exited with status $status. Check the display and Vulkan driver." >&2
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
if [[ -x $out && -f $out.toolchain && $(<"$out.toolchain") == "$BLOOD_TOOLCHAIN" && $force == 0 && ${1:-} != --test && ${1:-} != --build && $out -nt run.sh && $out -nt scripts/blood-env && $out -nt package.lock && $out -nt scripts/wgpu-cc &&
      -z $(find examples/gallery examples/launcher examples/desktop plasma linux/typeset linux/desktop linux/atspi examples/accessible workspace.blood \( -name '*.blood' -o -name '*.c' -o -name '*.inc' -o -name '*.h' -o -name '*.py' \) -newer "$out" -print -quit) ]]; then
    launch "$@"
fi
src=$(plasma_sdk)
staging=$(mktemp -d)
trap 'rm -r -- "$staging"' EXIT
entry=launcher
if (( desktop )); then
    entry=accessible
    plasma_stage_gallery "$src" "$staging" accessible
    cp "examples/desktop/$launcher.blood" "$staging/accessible/main.blood"
    export PLASMA_TEST_CC="$BLOOD_CC" BLOOD_CC="$PWD/scripts/native/atspi/cc" PLASMA_UI_INCLUDE="$staging/pkg/ui"
else
    plasma_stage_gallery "$src" "$staging"
fi
if [[ ${1:-} == --test ]]; then
    (cd "$staging" && blood --db "$PWD/.blood" test gallery)
else
    echo "Building Plasma UI for Blood with $(blood --version) ..." >&2
    (cd "$staging" && blood --db "$PWD/.blood" build "$entry.main" -o "$out")
    printf '%s\n' "$BLOOD_TOOLCHAIN" > "$out.toolchain"
    rm -r -- "$staging"
    trap - EXIT
    if [[ ${1:-} != --build ]]; then launch "$@"; fi
fi
