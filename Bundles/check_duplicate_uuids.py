#!/usr/bin/env python3
import json
from collections import Counter

def check_duplicate_uuids():
    """Check for duplicate UUIDs in the merged concepts.json"""
    
    # Load the merged concepts
    with open("output/concepts.json", 'r', encoding='utf-8') as f:
        concepts = json.load(f)
    
    # Extract all UUIDs
    uuids = []
    for concept in concepts:
        uuid = concept.get("uuid")
        if uuid:
            uuids.append(uuid)
    
    # Count UUIDs
    uuid_counts = Counter(uuids)
    duplicates = {uuid: count for uuid, count in uuid_counts.items() if count > 1}
    
    print(f"Total concepts: {len(concepts)}")
    print(f"Total UUIDs found: {len(uuids)}")
    print(f"Unique UUIDs: {len(set(uuids))}")
    print(f"Duplicate UUIDs: {len(duplicates)}")
    
    if duplicates:
        print("\nDuplicate UUIDs found:")
        for uuid, count in duplicates.items():
            print(f"  {uuid}: appears {count} times")
            
            # Find concepts with this UUID
            matching_concepts = [c for c in concepts if c.get("uuid") == uuid]
            for concept in matching_concepts:
                print(f"    - Concept: {concept.get('name', 'NO_NAME')}")
        return False
    else:
        print("\n✅ No duplicate UUIDs found - all UUIDs are unique!")
        return True

if __name__ == "__main__":
    check_duplicate_uuids()