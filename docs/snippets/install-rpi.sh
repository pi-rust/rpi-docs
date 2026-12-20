(
  script=$(mktemp) || exit 1
  trap 'rm -f "$script"' EXIT
  curl -fsSL --retry 2 --connect-timeout 10 --max-time 45 \
    -H 'Accept: application/vnd.github.raw+json' \
    'https://api.github.com/repos/bigfish1913/pi-rust/contents/scripts/install.sh?ref=v1.4.0' \
    -o "$script" || exit 1
  sh "$script" --version 1.4.0 --dir "$HOME/.local/bin" --cdn https://assets.bigfisharc.cn
) && export PATH="$HOME/.local/bin:$PATH" && rpi --version
