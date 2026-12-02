#!/usr/bin/env bash
set -euo pipefail

#rm -rf proberrors
#rm -rf conv1
#mkdir proberrors
#mkdir conv1
#python3 hwnorm1.py
#python3 proberrors.py
cd proberrors || exit 1
shopt -s nullglob
for VALUE in *.txt; do
	php ../link.php "$VALUE" "${VALUE}.html"
done
