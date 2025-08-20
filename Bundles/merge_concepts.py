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

def load_concepts_from_orgs():
    """Load concepts.json from all organization directories"""
    org_concepts = {}
    
    for org in ORGANIZATIONS:
        concepts_path = os.path.join(org, "concepts.json")
        if os.path.exists(concepts_path):
            try:
                with open(concepts_path, 'r', encoding='utf-8') as f:
                    concepts = json.load(f)
                    org_concepts[org] = concepts
                    print(f"Loaded {len(concepts)} concepts from {org}")
            except Exception as e:
                print(f"Error loading concepts from {org}: {e}")
        else:
            print(f"No concepts.json found for {org}")
    
    return org_concepts

def merge_concepts(org_concepts):
    """Merge concepts, handling duplicates and tracking choices"""
    # Track concepts by name
    concept_registry = {}  # name -> {"chosen_concept": concept, "all_uuids": [uuids], "sources": [orgs]}
    merged_concepts = []
    duplicate_report = []
    
    # Process each organization's concepts
    for org_name, concepts in org_concepts.items():
        for concept in concepts:
            concept_name = concept.get("name", "")
            concept_uuid = concept.get("uuid", "")
            
            if not concept_name or not concept_uuid:
                continue
                
            if concept_name not in concept_registry:
                # First occurrence - choose this one
                concept_registry[concept_name] = {
                    "chosen_concept": concept.copy(),
                    "all_uuids": [concept_uuid],
                    "sources": [org_name]
                }
            else:
                # Duplicate found - add to tracking
                concept_registry[concept_name]["all_uuids"].append(concept_uuid)
                concept_registry[concept_name]["sources"].append(org_name)
    
    # Build merged concepts list and duplicate report
    for concept_name, registry_entry in concept_registry.items():
        merged_concepts.append(registry_entry["chosen_concept"])
        
        # Add to duplicate report if there were multiple UUIDs
        if len(registry_entry["all_uuids"]) > 1:
            duplicate_report.append({
                "concept_name": concept_name,
                "all_uuids": registry_entry["all_uuids"],
                "chosen_uuid": registry_entry["chosen_concept"]["uuid"],
                "sources": registry_entry["sources"]
            })
    
    return merged_concepts, duplicate_report, concept_registry

def update_answer_uuids(merged_concepts, concept_registry):
    """Update answer UUIDs to match chosen concept UUIDs"""
    # Create UUID mapping from all UUIDs to chosen UUIDs
    uuid_mapping = {}
    for concept_name, registry_entry in concept_registry.items():
        chosen_uuid = registry_entry["chosen_concept"]["uuid"]
        for uuid in registry_entry["all_uuids"]:
            uuid_mapping[uuid] = chosen_uuid
    
    # Update answer UUIDs in coded concepts
    for concept in merged_concepts:
        if concept.get("dataType") == "Coded" and "answers" in concept:
            updated_answers = []
            for answer in concept["answers"]:
                answer_uuid = answer.get("uuid")
                if answer_uuid in uuid_mapping:
                    answer["uuid"] = uuid_mapping[answer_uuid]
                updated_answers.append(answer)
            concept["answers"] = updated_answers
    
    return merged_concepts

def main():
    print("Starting concept merge process...")
    
    # Load concepts from all organizations
    org_concepts = load_concepts_from_orgs()
    
    if not org_concepts:
        print("No concepts found to merge!")
        return
    
    print(f"\nProcessing concepts from {len(org_concepts)} organizations...")
    
    # Merge concepts and identify duplicates
    merged_concepts, duplicate_report, concept_registry = merge_concepts(org_concepts)
    
    print(f"Found {len(merged_concepts)} unique concepts")
    print(f"Found {len(duplicate_report)} concepts with duplicates")
    
    # Update answer UUIDs to match chosen concept UUIDs
    merged_concepts = update_answer_uuids(merged_concepts, concept_registry)
    
    # Create output directory if it doesn't exist
    os.makedirs("output", exist_ok=True)
    
    # Write merged concepts.json
    with open("output/concepts.json", 'w', encoding='utf-8') as f:
        json.dump(merged_concepts, f, ensure_ascii=False, indent=2)
    
    print(f"Created output/concepts.json with {len(merged_concepts)} concepts")
    
    # Write duplicate report
    with open("output/duplicate_concept_report.json", 'w', encoding='utf-8') as f:
        json.dump(duplicate_report, f, ensure_ascii=False, indent=2)
    
    print(f"Created output/duplicate_concept_report.json with {len(duplicate_report)} duplicate entries")
    
    # Print summary
    print(f"\nSummary:")
    print(f"- Total unique concepts: {len(merged_concepts)}")
    print(f"- Concepts with duplicates: {len(duplicate_report)}")
    total_concepts = sum(len(concepts) for concepts in org_concepts.values())
    print(f"- Original total concepts across all orgs: {total_concepts}")
    print(f"- Concepts deduplicated: {total_concepts - len(merged_concepts)}")

if __name__ == "__main__":
    main()