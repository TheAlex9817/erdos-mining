#!/bin/bash
# Regenerate hashes.txt: SHA-256 of every committed file of erdos/628,
# except hashes.txt itself, the build products and the scratch directory.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$here")
cd "$root"
find . -type f \
    ! -name hashes.txt \
    ! -name elt628 \
    ! -path './tmp/*' \
    -print0 \
  | sort -z \
  | xargs -0 sha256sum > hashes.txt
echo "hashes.txt: $(wc -l < hashes.txt) files"
