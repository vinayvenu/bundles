import os
import json
import csv
from glob import glob
from collections import defaultdict

BUNDLES = [
    "Ashwini",
    "Gram Seva Trust",
    "JSCS",
    "MLD Trust UAT",
    "Saaras Foundation UAT",
    "cini",
    "srijanprototype",
]

BUNDLES_DIR = os.path.dirname(os.path.abspath(__file__))
MAPPING_FILE = os.path.join(BUNDLES_DIR, "unified_concept_mapping.csv")

# Step 1: Parse mapping file to build old_uuid -> unified_uuid for each bundle
def load_uuid_mapping():
    mapping = defaultdict(dict)  # mapping[bundle][old_uuid] = unified_uuid
    with open(MAPPING_FILE, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Find the unified UUID (first non-empty UUID in row)
            unified_uuid = None
            for bundle in BUNDLES:
                col = f"{bundle} UUID"
                if row.get(col):
                    unified_uuid = row[col]
                    break
            if not unified_uuid:
                continue  # skip rows with no UUIDs
            for bundle in BUNDLES:
                col = f"{bundle} UUID"
                old_uuid = row.get(col)
                if old_uuid and old_uuid != unified_uuid:
                    mapping[bundle][old_uuid] = unified_uuid
    return mapping

def update_json_file(filepath, uuid_map):
    # Recursively update all UUIDs in the JSON file
    def replace_uuids(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, str) and v in uuid_map:
                    obj[k] = uuid_map[v]
                else:
                    replace_uuids(v)
        elif isinstance(obj, list):
            for i in range(len(obj)):
                replace_uuids(obj[i])
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    replace_uuids(data)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def main():
    uuid_mapping = load_uuid_mapping()
    report = []
    for bundle in BUNDLES:
        bundle_dir = os.path.join(BUNDLES_DIR, bundle)
        uuid_map = uuid_mapping.get(bundle, {})
        if not uuid_map:
            continue
        # Update concepts.json
        cfile = os.path.join(bundle_dir, 'concepts.json')
        if os.path.exists(cfile):
            update_json_file(cfile, uuid_map)
            report.append(f"Updated UUIDs in {cfile}")
        # Update all forms, rules, and encounters
        for subdir in ['forms', 'rules', 'encounters']:
            subdir_path = os.path.join(bundle_dir, subdir)
            if not os.path.isdir(subdir_path):
                continue
            for jsonfile in glob(os.path.join(subdir_path, '*.json')):
                update_json_file(jsonfile, uuid_map)
                report.append(f"Updated UUIDs in {jsonfile}")
    # Write report
    with open(os.path.join(BUNDLES_DIR, 'uuid_update_report.txt'), 'w', encoding='utf-8') as f:
        for line in report:
            f.write(line + '\n')
    print("UUID standardization complete. See uuid_update_report.txt for details.")

if __name__ == "__main__":
    main()
