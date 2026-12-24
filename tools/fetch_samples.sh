#!/usr/bin/env bash
# Lädt die CC0-Quellsammlungen nach samples/ (nicht im Repo), auf den Stand, aus dem drums.wav entstanden ist.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p samples && cd samples
get() { # Verzeichnis, URL, Commit, Pfade
  local dir=$1 url=$2 sha=$3; shift 3
  [ -d "$dir" ] || git clone -q --filter=blob:none --no-checkout "$url" "$dir"
  git -C "$dir" checkout -q "$sha" -- "$@"
}
get VCSL https://github.com/sgossner/VCSL.git c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e "Idiophones/Struck Idiophones/Cajon"
get world-percussion https://github.com/freepats/world-percussion.git e54eb2912a0d6d4444ab205d52f778e27da0fc96 samples/Bongos samples/Darbuka samples/HighConga
D=Samples
get virtuosity_drums https://github.com/sfzinstruments/virtuosity_drums.git 9f04cf9a734527edfbb0a4eee1f674e45bbf71bc $D/{oh,room,kickmic}/kick $D/{oh,room,snaremic}/snare $D/{oh,snaremic}/{hh,htom,ltom} $D/{oh,mid}/ride
