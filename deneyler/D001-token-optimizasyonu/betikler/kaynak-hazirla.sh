#!/usr/bin/env bash
set -euo pipefail

repo='https://github.com/wireservice/csvkit.git'
commit='43d09bf1f39382bc2d66c4f892c9814901179ff8'
if [[ $# -ne 1 ]]; then
    echo 'Kullanım: bash kaynak-hazirla.sh YENI_DIZIN' >&2
    exit 2
fi
hedef=$(realpath -m -- "$1")
kok=$(realpath -- "$(dirname -- "${BASH_SOURCE[0]}")/../../..")
case "$hedef/" in
    "$kok/"*) echo 'Çalışma dizini AjanLab deposunun dışında olmalı.' >&2; exit 2 ;;
esac
if [[ -e "$hedef" || -L "$hedef" ]]; then
    echo 'Hedef zaten var; mevcut dosyalara dokunulmadı.' >&2
    exit 2
fi
git clone --no-checkout -- "$repo" "$hedef"
git -C "$hedef" checkout --detach "$commit"
[[ "$(git -C "$hedef" rev-parse HEAD)" == "$commit" ]]
git -C "$hedef" remote set-url --push origin 'disabled://upstream'
printf 'Kaynak hazır: %s\nCommit: %s\n' "$hedef" "$commit"
