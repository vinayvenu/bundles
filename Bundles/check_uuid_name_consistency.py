#!/usr/bin/env python3
import json
from collections import defaultdict

def check_uuid_name_consistency():
    """Check if any UUID has multiple different concept names"""
    
    # Load the merged concepts
    with open("output/concepts.json", 'r', encoding='utf-8') as f:
        concepts = json.load(f)
    
    # Group concepts by UUID and track names
    uuid_to_names = defaultdict(set)
    uuid_to_concepts = defaultdict(list)
    
    for concept in concepts:
        uuid = concept.get("uuid")
        name = concept.get("name", "")
        
        if uuid and name:
            uuid_to_names[uuid].add(name)
            uuid_to_concepts[uuid].append(concept)
    
    # Find UUIDs with multiple names
    inconsistent_uuids = {}
    for uuid, names in uuid_to_names.items():
        if len(names) > 1:
            inconsistent_uuids[uuid] = {
                "names": list(names),
                "concepts": uuid_to_concepts[uuid]
            }
    
    print(f"Total concepts: {len(concepts)}")
    print(f"Total unique UUIDs: {len(uuid_to_names)}")
    print(f"UUIDs with multiple names: {len(inconsistent_uuids)}")
    
    if inconsistent_uuids:
        print(f"\n❌ Found {len(inconsistent_uuids)} UUIDs with multiple concept names:")
        print("=" * 80)
        
        for uuid, data in inconsistent_uuids.items():
            print(f"\nUUID: {uuid}")
            print(f"Names: {', '.join(data['names'])}")
            print("Concepts:")
            for concept in data['concepts']:
                print(f"  - Name: '{concept.get('name', 'NO_NAME')}'")
                print(f"    DataType: {concept.get('dataType', 'NO_TYPE')}")
                print(f"    Active: {concept.get('active', 'NO_ACTIVE')}")
                if concept.get('dataType') == 'Coded' and 'answers' in concept:
                    print(f"    Answers: {len(concept['answers'])} items")
                print()
        
        return False
    else:
        print("\n✅ All UUIDs have consistent concept names!")
        print("Each UUID maps to exactly one concept name.")
        return True

def check_name_uuid_consistency():
    """Check if any concept name has multiple different UUIDs"""
    
    # Load the merged concepts
    with open("output/concepts.json", 'r', encoding='utf-8') as f:
        concepts = json.load(f)
    
    # Group concepts by name and track UUIDs
    name_to_uuids = defaultdict(set)
    name_to_concepts = defaultdict(list)
    
    for concept in concepts:
        uuid = concept.get("uuid")
        name = concept.get("name", "")
        
        if uuid and name:
            name_to_uuids[name].add(uuid)
            name_to_concepts[name].append(concept)
    
    # Find names with multiple UUIDs
    inconsistent_names = {}
    for name, uuids in name_to_uuids.items():
        if len(uuids) > 1:
            inconsistent_names[name] = {
                "uuids": list(uuids),
                "concepts": name_to_concepts[name]
            }
    
    print(f"\nTotal unique concept names: {len(name_to_uuids)}")
    print(f"Names with multiple UUIDs: {len(inconsistent_names)}")
    
    if inconsistent_names:
        print(f"\n❌ Found {len(inconsistent_names)} concept names with multiple UUIDs:")
        print("=" * 80)
        
        for name, data in inconsistent_names.items():
            print(f"\nConcept Name: '{name}'")
            print(f"UUIDs: {', '.join(data['uuids'])}")
            print("Concepts:")
            for concept in data['concepts']:
                print(f"  - UUID: {concept.get('uuid', 'NO_UUID')}")
                print(f"    DataType: {concept.get('dataType', 'NO_TYPE')}")
                print(f"    Active: {concept.get('active', 'NO_ACTIVE')}")
                if concept.get('dataType') == 'Coded' and 'answers' in concept:
                    print(f"    Answers: {len(concept['answers'])} items")
                print()
        
        return False
    else:
        print("\n✅ All concept names have unique UUIDs!")
        print("Each concept name maps to exactly one UUID.")
        return True

if __name__ == "__main__":
    print("Checking UUID-Name Consistency in merged concepts.json")
    print("=" * 60)
    
    uuid_consistent = check_uuid_name_consistency()
    name_consistent = check_name_uuid_consistency()
    
    print("\n" + "=" * 60)
    if uuid_consistent and name_consistent:
        print("✅ OVERALL RESULT: Perfect UUID-Name consistency!")
        print("   - Each UUID maps to exactly one concept name")
        print("   - Each concept name maps to exactly one UUID")
    else:
        print("❌ OVERALL RESULT: Inconsistencies found!")
        if not uuid_consistent:
            print("   - Some UUIDs have multiple concept names")
        if not name_consistent:
            print("   - Some concept names have multiple UUIDs")