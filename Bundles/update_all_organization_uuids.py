#!/usr/bin/env python3
import os
import json
import glob
from collections import defaultdict

# Organization directories
ORGANIZATIONS = [
    "Ashwini",
    "Gram Seva Trust", 
    "JSCS",
    "MLD Trust UAT",
    "Saaras Foundation UAT",
    "cini",
    "srijanprototype"
]

def load_merged_concepts():
    """Load the standardized merged concepts.json"""
    with open("output/concepts.json", 'r', encoding='utf-8') as f:
        return json.load(f)

def create_name_to_uuid_mapping(merged_concepts):
    """Create mapping from concept name to standardized UUID"""
    name_to_uuid = {}
    for concept in merged_concepts:
        name = concept.get("name", "")
        uuid = concept.get("uuid", "")
        if name and uuid:
            name_to_uuid[name] = uuid
    return name_to_uuid

def create_org_uuid_mappings(org_name, name_to_standardized_uuid):
    """Create old UUID to new UUID mapping for a specific organization"""
    concepts_path = os.path.join(org_name, "concepts.json")
    uuid_mapping = {}
    
    if not os.path.exists(concepts_path):
        return uuid_mapping
    
    try:
        with open(concepts_path, 'r', encoding='utf-8') as f:
            org_concepts = json.load(f)
        
        for concept in org_concepts:
            old_uuid = concept.get("uuid", "")
            concept_name = concept.get("name", "")
            
            if old_uuid and concept_name and concept_name in name_to_standardized_uuid:
                new_uuid = name_to_standardized_uuid[concept_name]
                if old_uuid != new_uuid:
                    uuid_mapping[old_uuid] = new_uuid
        
        print(f"Created {len(uuid_mapping)} UUID mappings for {org_name}")
        return uuid_mapping
        
    except Exception as e:
        print(f"Error processing {org_name}: {e}")
        return {}

def update_json_file(file_path, uuid_mapping):
    """Update all UUIDs in a JSON file"""
    if not uuid_mapping:
        return 0, 0
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        replacements_made = 0
        
        def replace_uuids_recursive(obj):
            nonlocal replacements_made
            
            if isinstance(obj, dict):
                for key, value in obj.items():
                    if isinstance(value, str) and value in uuid_mapping:
                        obj[key] = uuid_mapping[value]
                        replacements_made += 1
                    else:
                        replace_uuids_recursive(value)
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    if isinstance(item, str) and item in uuid_mapping:
                        obj[i] = uuid_mapping[item]
                        replacements_made += 1
                    else:
                        replace_uuids_recursive(item)
        
        replace_uuids_recursive(data)
        
        if replacements_made > 0:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        
        return replacements_made, 1
        
    except Exception as e:
        print(f"Error updating {file_path}: {e}")
        return 0, 0

def find_all_json_files(org_dir):
    """Find all JSON files in an organization directory"""
    json_files = []
    
    # Get all .json files recursively
    pattern = os.path.join(org_dir, "**", "*.json")
    json_files.extend(glob.glob(pattern, recursive=True))
    
    # Also get .json files in the root directory
    pattern = os.path.join(org_dir, "*.json")
    json_files.extend(glob.glob(pattern))
    
    # Remove duplicates and sort
    return sorted(list(set(json_files)))

def update_organization(org_name, name_to_standardized_uuid):
    """Update all files in an organization with standardized UUIDs"""
    print(f"\nProcessing organization: {org_name}")
    
    # Create UUID mapping for this organization
    uuid_mapping = create_org_uuid_mappings(org_name, name_to_standardized_uuid)
    
    if not uuid_mapping:
        print(f"  No UUID mappings needed for {org_name}")
        return {
            "organization": org_name,
            "uuid_mappings": 0,
            "files_processed": 0,
            "files_updated": 0,
            "total_replacements": 0,
            "updated_files": []
        }
    
    # Find all JSON files
    json_files = find_all_json_files(org_name)
    print(f"  Found {len(json_files)} JSON files")
    
    # Update each file
    total_replacements = 0
    files_updated = 0
    updated_files = []
    
    for file_path in json_files:
        replacements, processed = update_json_file(file_path, uuid_mapping)
        total_replacements += replacements
        if replacements > 0:
            files_updated += 1
            updated_files.append({
                "file": file_path,
                "replacements": replacements
            })
            print(f"    Updated {file_path}: {replacements} replacements")
    
    result = {
        "organization": org_name,
        "uuid_mappings": len(uuid_mapping),
        "files_processed": len(json_files),
        "files_updated": files_updated,
        "total_replacements": total_replacements,
        "updated_files": updated_files,
        "uuid_mapping_details": uuid_mapping
    }
    
    print(f"  Summary: {files_updated} files updated, {total_replacements} total replacements")
    return result

def validate_json_files(org_name):
    """Validate that all JSON files are still valid after updates"""
    json_files = find_all_json_files(org_name)
    invalid_files = []
    
    for file_path in json_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                json.load(f)
        except Exception as e:
            invalid_files.append({
                "file": file_path,
                "error": str(e)
            })
    
    return invalid_files

def main():
    print("Starting comprehensive UUID standardization across all organizations...")
    
    # Load merged concepts and create mapping
    print("\n1. Loading standardized concepts...")
    merged_concepts = load_merged_concepts()
    name_to_standardized_uuid = create_name_to_uuid_mapping(merged_concepts)
    
    print(f"Loaded {len(merged_concepts)} standardized concepts")
    print(f"Created name-to-UUID mapping for {len(name_to_standardized_uuid)} concepts")
    
    # Process each organization
    print("\n2. Processing organizations...")
    all_results = []
    
    for org_name in ORGANIZATIONS:
        if os.path.exists(org_name):
            result = update_organization(org_name, name_to_standardized_uuid)
            all_results.append(result)
        else:
            print(f"Organization directory {org_name} not found")
    
    # Validate all files
    print("\n3. Validating JSON files...")
    validation_results = {}
    for org_name in ORGANIZATIONS:
        if os.path.exists(org_name):
            invalid_files = validate_json_files(org_name)
            validation_results[org_name] = invalid_files
            if invalid_files:
                print(f"  ❌ {org_name}: {len(invalid_files)} invalid JSON files")
                for invalid in invalid_files[:3]:  # Show first 3
                    print(f"    - {invalid['file']}: {invalid['error']}")
            else:
                print(f"  ✅ {org_name}: All JSON files valid")
    
    # Generate comprehensive report
    print("\n4. Generating report...")
    report = {
        "summary": {
            "total_organizations": len(all_results),
            "total_files_processed": sum(r["files_processed"] for r in all_results),
            "total_files_updated": sum(r["files_updated"] for r in all_results),
            "total_replacements": sum(r["total_replacements"] for r in all_results),
            "standardized_concepts": len(merged_concepts)
        },
        "organization_results": all_results,
        "validation_results": validation_results
    }
    
    # Save report
    os.makedirs("output", exist_ok=True)
    with open("output/uuid_standardization_full_report.json", 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    # Print final summary
    print(f"\nFinal Summary:")
    print(f"==============")
    print(f"Organizations processed: {report['summary']['total_organizations']}")
    print(f"JSON files processed: {report['summary']['total_files_processed']}")
    print(f"JSON files updated: {report['summary']['total_files_updated']}")
    print(f"Total UUID replacements: {report['summary']['total_replacements']}")
    
    # Show per-organization summary
    print(f"\nPer-organization summary:")
    for result in all_results:
        org = result["organization"]
        print(f"  {org}: {result['files_updated']} files, {result['total_replacements']} replacements")
    
    # Validation summary
    total_invalid = sum(len(invalid) for invalid in validation_results.values())
    if total_invalid == 0:
        print(f"\n✅ All JSON files remain valid after updates")
    else:
        print(f"\n❌ {total_invalid} JSON files have validation errors")
    
    print(f"\nDetailed report saved to: output/uuid_standardization_full_report.json")

if __name__ == "__main__":
    main()