#!/bin/sh
# Standardize program UUIDs in-place using mapping CSV
# Usage: sh standardize_program_uuids_inplace.sh

MAPPING_FILE="unified_program_mapping.csv"
BUNDLES_DIR="."

if [ ! -f "$MAPPING_FILE" ]; then
  echo "Mapping file $MAPPING_FILE not found!"
  exit 1
fi

# For each row in the mapping CSV (skip header)
tail -n +2 "$MAPPING_FILE" | while IFS=',' read -r NAME ASHWINI GRAMSEVA JSCS MLD SAARAS CINI SRIJAN UNIFIED
  do
    for OLD_UUID in "$ASHWINI" "$GRAMSEVA" "$JSCS" "$MLD" "$SAARAS" "$CINI" "$SRIJAN"
    do
      if [ -n "$OLD_UUID" ] && [ "$OLD_UUID" != "$UNIFIED" ]; then
        # Find and replace all occurrences of OLD_UUID with UNIFIED in all JSON files
        find "$BUNDLES_DIR" -type f -name '*.json' -exec sed -i '' "s/$OLD_UUID/$UNIFIED/g" {} +
      fi
    done
  done

echo "Program UUID standardization complete."
