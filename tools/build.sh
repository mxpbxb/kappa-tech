#!/usr/bin/env bash
# Builds Kappa Tech: its art and data, its tests against the pinned SDK, and the package
# (mod/target/horizon-mod/kappa_tech.hmod, copied to release/).
set -uo pipefail
. "$HOME/.cargo/env"
P="$HOME/horizon-dev/kappa-tech"
T="${HORIZON_MOD_TOOL:-$HOME/horizon-dev/chm-target/release/cargo-horizon-mod}"
V=$(grep -m1 '^version' "$P/mod/horizon-mod.toml" | cut -d'"' -f2)
cd /tmp
echo "== content"
python3 -I "$P/gen_content.py" || exit 1
python3 -I "$P/tools/gen_universal.py" || exit 1
python3 -I "$P/tools/gen_recipes.py" || exit 1
python3 -I "$P/tools/gen_guide_recipes.py" || exit 1
echo "== tests"
cd "$P/mod"
cargo test --lib -j 6 2>&1 \
  | grep -E '^error|^warning|^ +--> src|^test |test result|could not compile|panicked' -A7 | cut -c1-220 | tail -150
rc=${PIPESTATUS[0]}
[ "$rc" = 0 ] || { echo "TESTS FAILED rc=$rc"; exit 1; }
echo "== check"
"$T" horizon-mod check 2>&1 | tail -8
echo "== build"
"$T" horizon-mod build 2>&1 | tail -6
[ "${PIPESTATUS[0]}" = 0 ] || { echo "BUILD FAILED"; exit 1; }
mkdir -p "$P/release"
cp target/horizon-mod/kappa_tech.hmod "$P/release/kappa_tech-$V.hmod" && ls -l "$P/release"
