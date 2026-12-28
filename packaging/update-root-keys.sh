#!/usr/bin/env bash
# Update packaging/trusted_root.json to the current Sigstore root keys.
#   packaging/update-root-keys.sh    print "unchanged", or raise the patch version and print the new version
# sigstore verifies the keys through the TUF repository of Sigstore. The caches are in .local_assets/root-keys/.
# Run it after run.sh test: that makes the venv.
set -euo pipefail

PACKAGE=maya-hostops
dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
keys="$dir/packaging/trusted_root.json"
cache="$dir/.local_assets/root-keys"

rm -rf "$cache"
mkdir -p "$cache"
XDG_CACHE_HOME="$cache/cache" XDG_DATA_HOME="$cache/data" \
    "$dir/.venv/bin/python" -m sigstore plumbing update-trust-root >&2
new="$(find "$cache/cache" -type f -name trusted_root.json)"
[[ -f "$new" ]] || { echo "error: sigstore gave no file trusted_root.json, or more than one" >&2; exit 1; }
if cmp -s "$new" "$keys"; then
    echo unchanged
    exit 0
fi
install -m 0644 "$new" "$keys"

IFS=. read -r major minor patch < "$dir/packaging/VERSION"
version="$major.$minor.$((patch + 1))"
echo "$version" > "$dir/packaging/VERSION"
entry="## $PACKAGE $version — $(date -u +%Y-%m-%d) — $(git -C "$dir" rev-parse --short=12 HEAD)

### Functional changes
- The package has the current Sigstore root keys."
{
    printf '# Releases\n\n%s\n' "$entry"
    tail -n +2 "$dir/RELEASES.md"
} > "$cache/RELEASES.md"
cat "$cache/RELEASES.md" > "$dir/RELEASES.md"
echo "$version"
