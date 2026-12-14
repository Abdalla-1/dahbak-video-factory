#!/usr/bin/env bash
set -euo pipefail

# Import the approved Dahbak master without modifying the source.
# Usage:
#   SOURCE_MP4=/path/to/karat-24-vs-21.mp4 ./scripts/import-approved-master.sh
# Optional:
#   DEST_DIR=assets/approved/karat-24-vs-21

readonly EXPECTED_SHA256="eca60fefdac894404c11ba708b6861a9018c70a14b9d9b05418c33e421a3c378"
readonly DEFAULT_DEST_DIR="assets/approved/karat-24-vs-21"
SOURCE_MP4="${SOURCE_MP4:-}"
DEST_DIR="${DEST_DIR:-$DEFAULT_DEST_DIR}"
DEST_MP4="$DEST_DIR/karat-24-vs-21.mp4"

if [[ -z "$SOURCE_MP4" || ! -f "$SOURCE_MP4" ]]; then
  echo "Set SOURCE_MP4 to the downloaded approved MP4 file." >&2
  exit 2
fi
command -v sha256sum >/dev/null
command -v ffprobe >/dev/null

actual_sha="$(sha256sum "$SOURCE_MP4" | awk '{print $1}')"
if [[ "$actual_sha" != "$EXPECTED_SHA256" ]]; then
  echo "Source hash mismatch; refusing import." >&2
  echo "Expected: $EXPECTED_SHA256" >&2
  echo "Actual:   $actual_sha" >&2
  exit 3
fi

metadata="$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate -of csv=p=0 "$SOURCE_MP4")"
[[ "$metadata" == "h264,1080,1920,30/1" ]] || {
  echo "Unexpected video stream metadata: $metadata" >&2
  exit 4
}
duration="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SOURCE_MP4")"
[[ "$duration" == "43.000000" ]] || {
  echo "Unexpected duration: $duration" >&2
  exit 5
}

mkdir -p "$DEST_DIR"
if [[ -e "$DEST_MP4" ]]; then
  existing_sha="$(sha256sum "$DEST_MP4" | awk '{print $1}')"
  [[ "$existing_sha" == "$EXPECTED_SHA256" ]] || {
    echo "Destination exists with different content; refusing to overwrite." >&2
    exit 6
  }
  echo "Approved master already imported and verified: $DEST_MP4"
  exit 0
fi

install -m 0444 -- "$SOURCE_MP4" "$DEST_MP4"
printf '%s  %s\n' "$EXPECTED_SHA256" "$(basename "$DEST_MP4")" > "$DEST_DIR/SHA256SUMS"
chmod 0444 "$DEST_DIR/SHA256SUMS"
echo "Imported immutable approved master: $DEST_MP4"
