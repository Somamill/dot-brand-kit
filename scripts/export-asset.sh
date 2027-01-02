#!/bin/sh
set -eu

if [ "$#" -ne 3 ]; then
  echo "Usage: $0 SOURCE OUTPUT.png MAX_WIDTH" >&2
  exit 2
fi

source_path=$1
output_path=$2
width=$3
case "$output_path" in
  *.png) ;;
  *) echo "Output must end in .png" >&2; exit 2 ;;
esac
case "$width" in
  ''|*[!0-9]*) echo "Width must be a positive integer" >&2; exit 2 ;;
esac
if [ "$width" -le 0 ] || [ ! -f "$source_path" ] || [ -e "$output_path" ] || [ -L "$output_path" ]; then
  echo "Supply an existing source, a new output path and a positive width" >&2
  exit 2
fi
case "$source_path" in -*) source_path=./$source_path ;; esac
case "$output_path" in -*) output_path=./$output_path ;; esac

work=$(mktemp -d "$(dirname "$output_path")/.asset-export.XXXXXX")
trap 'rm -f "$work/result.png"; rmdir "$work"' EXIT
vips thumbnail "$source_path" "$work/result.png" "$width" --size down
vipsheader -f width "$work/result.png"
vipsheader -f height "$work/result.png"
ln "$work/result.png" "$output_path"
