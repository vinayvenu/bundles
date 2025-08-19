#!/bin/bash
# This script standardizes UUIDs in all JSON files in each bundle folder using the mapping from unified_concept_mapping.csv
# Usage: bash standardize_uuids_inplace.sh

set -e
MAPPING_FILE="unified_concept_mapping.csv"
BUNDLES=("Ashwini" "Gram Seva Trust" "JSCS" "MLD Trust UAT" "Saaras Foundation UAT" "cini" "srijanprototype")

# Build sed replacements for each bundle
for BUNDLE in "${BUNDLES[@]}"; do
  echo "Processing $BUNDLE..."
  # Determine the column index for this bundle's UUID
  BUNDLE_COL=$(head -1 "$MAPPING_FILE" | tr ',' '\n' | grep -n "^${BUNDLE} UUID$" | cut -d: -f1)
  if [ -z "$BUNDLE_COL" ]; then
    echo "Column for $BUNDLE not found in mapping file. Skipping."
    continue
  fi
  # Extract mapping: old_uuid,new_uuid (using POSIX awk)
  awk -F',' -v bcol="$BUNDLE_COL" 'NR==1 {for(i=3;i<=NF;i++) if(i!=bcol) other[i]=$i; next} NR>1 && $bcol!="" { for(i in other) if($i!=""&&i!=bcol){ print $bcol "," $i; break } }' "$MAPPING_FILE" > "/tmp/${BUNDLE}_uuid_map.csv"
  # For each mapping, replace in all .json files
  while IFS=, read -r old new; do
    if [ -n "$old" ] && [ -n "$new" ]; then
      find "$BUNDLE" -type f -name '*.json' -exec sed -i '' "s/$old/$new/g" {} +
    fi
  done < "/tmp/${BUNDLE}_uuid_map.csv"
  rm "/tmp/${BUNDLE}_uuid_map.csv"
done

echo "UUID standardization complete. All JSON files in each bundle have been updated in-place."
