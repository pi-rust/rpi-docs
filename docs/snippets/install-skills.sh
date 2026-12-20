(
  set -eu
  zone=rust
  version=0.1.5
  release="https://github.com/pi-rust/rpi-skills/releases/download/v$version"
  work=$(mktemp -d "${TMPDIR:-/tmp}/rpi-skills.XXXXXX")
  work=$(cd "$work" && pwd -P)
  trap 'rm -rf "$work"' EXIT
  asset="$zone-$version.zip"
  curl -fsSL --connect-timeout 10 --retry 2 "$release/$zone.json" -o "$work/manifest.json"
  digest=$(jq -er --arg name "$zone" --arg version "$version" --arg asset "$asset" '
    select(.name == $name and .version == $version and .asset == $asset)
    | .sha256 | select(test("^[0-9a-f]{64}$"))
  ' "$work/manifest.json")
  curl -fsSL --connect-timeout 10 --retry 2 "$release/$asset" -o "$work/$asset"
  printf '%s  %s\n' "$digest" "$work/$asset" | shasum -a 256 -c
  unzip -q "$work/$asset" 'skills/*' -d "$work"
  for directory in "$work"/skills/*/; do
    rpi import skill "$(basename "$directory")" --path "$directory" \
      --scope project --version "$version"
  done
)
