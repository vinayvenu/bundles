#!/usr/bin/env python3
import os
import json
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

def load_all_original_concepts():
    """Load all original concepts from organization directories"""
    all_original_concepts = {}  # uuid -> {concept, org}
    
    for org in ORGANIZATIONS:
        concepts_path = os.path.join(org, "concepts.json")
        if os.path.exists(concepts_path):
            try:
                with open(concepts_path, 'r', encoding='utf-8') as f:
                    concepts = json.load(f)
                    for concept in concepts:
                        uuid = concept.get("uuid")
                        if uuid:
                            if uuid in all_original_concepts:
                                # Track multiple sources for same UUID
                                if isinstance(all_original_concepts[uuid]["org"], list):
                                    all_original_concepts[uuid]["org"].append(org)
                                else:
                                    all_original_concepts[uuid]["org"] = [all_original_concepts[uuid]["org"], org]
                            else:
                                all_original_concepts[uuid] = {
                                    "concept": concept,
                                    "org": org
                                }
                print(f"Loaded {len(concepts)} concepts from {org}")
            except Exception as e:
                print(f"Error loading concepts from {org}: {e}")
    
    return all_original_concepts

def load_merged_concepts():
    """Load the merged concepts.json"""
    with open("output/concepts.json", 'r', encoding='utf-8') as f:
        return json.load(f)

def check_uuid_name_duplicates(merged_concepts):
    """Check for UUIDs with different names and names with different UUIDs"""
    uuid_to_names = defaultdict(set)
    name_to_uuids = defaultdict(set)
    
    for concept in merged_concepts:
        uuid = concept.get("uuid")
        name = concept.get("name", "")
        
        if uuid and name:
            uuid_to_names[uuid].add(name)
            name_to_uuids[name].add(uuid)
    
    # Find UUIDs with multiple names
    uuid_conflicts = {}
    for uuid, names in uuid_to_names.items():
        if len(names) > 1:
            uuid_conflicts[uuid] = list(names)
    
    # Find names with multiple UUIDs
    name_conflicts = {}
    for name, uuids in name_to_uuids.items():
        if len(uuids) > 1:
            name_conflicts[name] = list(uuids)
    
    return uuid_conflicts, name_conflicts

def check_datatype_consistency(merged_concepts, original_concepts):
    """Check if merged concepts have datatypes that don't match any original concept"""
    datatype_mismatches = []
    
    for merged_concept in merged_concepts:
        uuid = merged_concept.get("uuid")
        merged_name = merged_concept.get("name", "")
        merged_datatype = merged_concept.get("dataType", "")
        
        if not uuid:
            continue
        
        # Find all original concepts with this UUID or name
        original_matches = []
        
        # Check by UUID
        if uuid in original_concepts:
            original_matches.append({
                "match_type": "uuid",
                "concept": original_concepts[uuid]["concept"],
                "org": original_concepts[uuid]["org"]
            })
        
        # Check by name across all original concepts
        for orig_uuid, orig_data in original_concepts.items():
            orig_concept = orig_data["concept"]
            if orig_concept.get("name") == merged_name and orig_uuid != uuid:
                original_matches.append({
                    "match_type": "name",
                    "concept": orig_concept,
                    "org": orig_data["org"]
                })
        
        # Check if merged datatype matches any original
        datatype_found = False
        matching_datatypes = set()
        
        for match in original_matches:
            orig_datatype = match["concept"].get("dataType", "")
            matching_datatypes.add(orig_datatype)
            if orig_datatype == merged_datatype:
                datatype_found = True
                break
        
        if not datatype_found and original_matches:
            datatype_mismatches.append({
                "merged_concept": {
                    "uuid": uuid,
                    "name": merged_name,
                    "dataType": merged_datatype
                },
                "original_datatypes": list(matching_datatypes),
                "original_matches": original_matches
            })
    
    return datatype_mismatches

def generate_verification_report(uuid_conflicts, name_conflicts, datatype_mismatches, merged_concepts, original_concepts):
    """Generate comprehensive verification report"""
    
    report = {
        "summary": {
            "total_merged_concepts": len(merged_concepts),
            "total_original_concepts": len(original_concepts),
            "uuid_name_conflicts": len(uuid_conflicts),
            "name_uuid_conflicts": len(name_conflicts),
            "datatype_mismatches": len(datatype_mismatches)
        },
        "issues_found": {
            "uuid_with_multiple_names": [],
            "name_with_multiple_uuids": [],
            "datatype_mismatches": []
        }
    }
    
    # UUID conflicts - same UUID with different names
    for uuid, names in uuid_conflicts.items():
        # Find concepts with this UUID
        conflicting_concepts = [c for c in merged_concepts if c.get("uuid") == uuid]
        report["issues_found"]["uuid_with_multiple_names"].append({
            "uuid": uuid,
            "conflicting_names": names,
            "concepts": conflicting_concepts
        })
    
    # Name conflicts - same name with different UUIDs
    for name, uuids in name_conflicts.items():
        # Find concepts with this name
        conflicting_concepts = [c for c in merged_concepts if c.get("name") == name]
        report["issues_found"]["name_with_multiple_uuids"].append({
            "name": name,
            "conflicting_uuids": uuids,
            "concepts": conflicting_concepts
        })
    
    # Datatype mismatches
    report["issues_found"]["datatype_mismatches"] = datatype_mismatches
    
    return report

def main():
    print("Starting comprehensive concept integrity verification...")
    
    # Load all data
    print("\n1. Loading original concepts from all organizations...")
    original_concepts = load_all_original_concepts()
    
    print("\n2. Loading merged concepts...")
    merged_concepts = load_merged_concepts()
    
    print(f"\nLoaded {len(original_concepts)} unique original concepts")
    print(f"Loaded {len(merged_concepts)} merged concepts")
    
    # Run checks
    print("\n3. Checking for UUID-name consistency...")
    uuid_conflicts, name_conflicts = check_uuid_name_duplicates(merged_concepts)
    
    print("\n4. Checking for datatype consistency...")
    datatype_mismatches = check_datatype_consistency(merged_concepts, original_concepts)
    
    # Generate report
    print("\n5. Generating verification report...")
    report = generate_verification_report(
        uuid_conflicts, name_conflicts, datatype_mismatches, 
        merged_concepts, original_concepts
    )
    
    # Save report
    os.makedirs("output", exist_ok=True)
    with open("output/concept_integrity_report.json", 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    # Print summary
    print(f"\nVerification Results:")
    print(f"==================")
    print(f"1. UUIDs with multiple names: {report['summary']['uuid_name_conflicts']}")
    print(f"2. Names with multiple UUIDs: {report['summary']['name_uuid_conflicts']}")
    print(f"3. Datatype mismatches: {report['summary']['datatype_mismatches']}")
    
    if report['summary']['uuid_name_conflicts'] == 0:
        print("   ✅ No UUIDs have multiple names")
    else:
        print(f"   ❌ Found {report['summary']['uuid_name_conflicts']} UUIDs with multiple names")
        for issue in report["issues_found"]["uuid_with_multiple_names"][:3]:
            print(f"      - UUID {issue['uuid']}: names {issue['conflicting_names']}")
    
    if report['summary']['name_uuid_conflicts'] == 0:
        print("   ✅ No names have multiple UUIDs")
    else:
        print(f"   ❌ Found {report['summary']['name_uuid_conflicts']} names with multiple UUIDs")
        for issue in report["issues_found"]["name_with_multiple_uuids"][:3]:
            print(f"      - Name '{issue['name']}': UUIDs {len(issue['conflicting_uuids'])} different")
    
    if report['summary']['datatype_mismatches'] == 0:
        print("   ✅ All datatypes match original concepts")
    else:
        print(f"   ❌ Found {report['summary']['datatype_mismatches']} datatype mismatches")
        for issue in report["issues_found"]["datatype_mismatches"][:3]:
            merged = issue["merged_concept"]
            print(f"      - '{merged['name']}' ({merged['uuid']}): merged={merged['dataType']}, original={issue['original_datatypes']}")
    
    print(f"\nDetailed report saved to: output/concept_integrity_report.json")
    
    # Overall assessment
    total_issues = (report['summary']['uuid_name_conflicts'] + 
                   report['summary']['name_uuid_conflicts'] + 
                   report['summary']['datatype_mismatches'])
    
    if total_issues == 0:
        print("\n🎉 OVERALL: Perfect concept integrity! No issues found.")
    else:
        print(f"\n⚠️  OVERALL: Found {total_issues} integrity issues that need attention.")

if __name__ == "__main__":
    main()