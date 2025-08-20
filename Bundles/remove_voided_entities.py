import os
import json
import re

# --- CONFIG ---
ORG_DIR = "/Users/samanvay/bundles/Bundles"
KEY_FILES = [
    "concepts.json",
    "formMappings.json",
    "programs.json",
    "subjectTypes.json"
]

# --- HELPERS ---
def is_voided_form(filename):
    return re.search(r"\\(voided~\\d+\\)", filename)

def remove_voided_forms(forms_dir):
    for fname in os.listdir(forms_dir):
        if fname.endswith(".json") and is_voided_form(fname):
            os.remove(os.path.join(forms_dir, fname))
            print(f"Deleted voided form: {fname}")

def filter_concepts(path):
    with open(path) as f:
        arr = json.load(f)
    new_arr = [c for c in arr if c.get("active", True)]
    with open(path, "w") as f:
        json.dump(new_arr, f, indent=2)
    print(f"Filtered voided concepts in {os.path.basename(path)}")

def filter_programs(path):
    with open(path) as f:
        arr = json.load(f)
    new_arr = [p for p in arr if not p.get("voided", False)]
    with open(path, "w") as f:
        json.dump(new_arr, f, indent=2)
    print(f"Filtered voided programs in {os.path.basename(path)}")

def filter_subject_types(path):
    with open(path) as f:
        arr = json.load(f)
    new_arr = [s for s in arr if not s.get("voided", False) and not is_voided_form(s.get("name", ""))]
    with open(path, "w") as f:
        json.dump(new_arr, f, indent=2)
    print(f"Filtered voided subjectTypes in {os.path.basename(path)}")

def filter_form_mappings(path):
    with open(path) as f:
        arr = json.load(f)
    new_arr = [m for m in arr if not m.get("voided", False) and m.get("formName") and not is_voided_form(m["formName"])]
    with open(path, "w") as f:
        json.dump(new_arr, f, indent=2)
    print(f"Filtered voided formMappings in {os.path.basename(path)}")

def process_org(org_path):
    forms_dir = os.path.join(org_path, "forms")
    if os.path.isdir(forms_dir):
        remove_voided_forms(forms_dir)
    for keyfile in KEY_FILES:
        path = os.path.join(org_path, keyfile)
        if not os.path.isfile(path):
            continue
        if keyfile == "concepts.json":
            filter_concepts(path)
        elif keyfile == "programs.json":
            filter_programs(path)
        elif keyfile == "subjectTypes.json":
            filter_subject_types(path)
        elif keyfile == "formMappings.json":
            filter_form_mappings(path)

def main():
    for org in os.listdir(ORG_DIR):
        org_path = os.path.join(ORG_DIR, org)
        if not os.path.isdir(org_path):
            continue
        print(f"Processing {org}...")
        process_org(org_path)

if __name__ == "__main__":
    main()
