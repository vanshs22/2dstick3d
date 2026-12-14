# sourced by stills.sh / render.sh: render environment from env vars (REALISM_PLAN M0)
#   GL=swangle|angle-egl|egl|vulkan   software GL by default; on a GPU box benchmark the others (tools/render_bench.sh)
#   LOOK_TIER=final|preview           preview = 2048 shadow map, cheaper AO (src/engine/look/look.ts TIER); default final
#   RES=720                           output WIDTH in px of the 1080x1920 Video comp (720 -> 720x1280, the test size); unset = 1080
#   MB=1                              motion blur (render.sh only, final tier): 4 sub-frame passes per chunk averaged by tools/motion_blur.py, 4x render time
#   CHROME=<path>                     headless shell; default = first chrome-headless-shell found in the usual places
GLF=${GL:-swangle}
CH=${CHROME:-$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell /root/.cache/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1)}
[ -x "$CH" ] || { echo "no chrome-headless-shell: set CHROME=<path>"; exit 1; }
# the scale is passed at full precision: %.4f turned 720/1080 into 0.6667 and 0.6667 x 1920 = 1280.06, which Remotion rejects as a non-integer height (gpu4)
SC=; [ -n "$RES" ] && SC=--scale=$(awk "BEGIN{printf \"%.17g\", $RES/1080}")
if [ "$LOOK_TIER" = preview ]; then PROPS=${PROPS:-'{"exp":"preview"}'}; fi
