#!/bin/sh
set -eu
cd "$(dirname "$0")"
[ "$#" = 1 ] && [ -d "$1" ] || { echo "Usage: sh install.sh /absolute/path/to/site-document-root" >&2;exit 2; }
case "$1" in /*) ;; *) exit 2;; esac
root=$(realpath "$1")
[ "$root" != / ] || exit 2
target=$root/nba
[ ! -L "$target" ] || { echo "Refusing a symlink" >&2; exit 1; }
if [ -e "$target" ]; then
 [ -f "$target/.baseline-owner" ] && [ ! -L "$target/index.html" ] || { echo "Existing /nba/ is not managed by Baseline. No changes made." >&2;exit 1; }
else
 mkdir -m 755 "$target"
 touch "$target/.baseline-owner"
fi
test -s public/index.html
stage=$(mktemp "$target/.stage-XXXXXXXX")
trap 'rm -f "$stage"' EXIT
install -m 644 public/index.html "$stage"
cmp "$stage" public/index.html
mv -fT "$stage" "$target/index.html"
echo "Published $target/index.html. Verify /nba/ on the chosen website."
