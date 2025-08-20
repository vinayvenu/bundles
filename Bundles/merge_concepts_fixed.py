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
    """Merge concepts, handling duplicates by both name and UUID"""
    # Track concepts by name AND by UUID
    name_registry = {}  # name -> {"chosen_concept": concept, "all_uuids": [uuids], "sources": [orgs]}
    uuid_registry = {}  # uuid -> {"chosen_concept": concept, "all_names": [names], "sources": [orgs]}
    
    merged_concepts = []
    duplicate_report = []
    
    # Process each organization's concepts
    for org_name, concepts in org_concepts.items():
        for concept in concepts:
            concept_name = concept.get("name", "")
            concept_uuid = concept.get("uuid", "")
            
            if not concept_name or not concept_uuid:
                continue
            
            # Track by name
            if concept_name not in name_registry:
                name_registry[concept_name] = {
                    "chosen_concept": concept.copy(),
                    "all_uuids": [concept_uuid],
                    "sources": [org_name]
                }
            else:
                name_registry[concept_name]["all_uuids"].append(concept_uuid)
                name_registry[concept_name]["sources"].append(org_name)
            
            # Track by UUID
            if concept_uuid not in uuid_registry:
                uuid_registry[concept_uuid] = {
                    "chosen_concept": concept.copy(),
                    "all_names": [concept_name],
                    "sources": [org_name]
                }
            else:
                uuid_registry[concept_uuid]["all_names"].append(concept_name)
                uuid_registry[concept_uuid]["sources"].append(org_name)
    
    # Use UUID as the primary key for uniqueness (since UUIDs should be unique)
    for concept_uuid, registry_entry in uuid_registry.items():
        merged_concepts.append(registry_entry["chosen_concept"])
        
        # Add to duplicate report if there were multiple names or sources
        if len(registry_entry["all_names"]) > 1 or len(set(registry_entry["sources"])) > 1:
            duplicate_report.append({
                "concept_uuid": concept_uuid,
                "all_names": list(set(registry_entry["all_names"])),  # Remove duplicate names
                "chosen_name": registry_entry["chosen_concept"]["name"],
                "sources": registry_entry["sources"]
            })
    
    # Also report name duplicates with different UUIDs
    name_duplicates = []
    for concept_name, registry_entry in name_registry.items():
        unique_uuids = list(set(registry_entry["all_uuids"]))
        if len(unique_uuids) > 1:
            name_duplicates.append({
                "concept_name": concept_name,
                "all_uuids": unique_uuids,
                "chosen_uuid": registry_entry["chosen_concept"]["uuid"],
                "sources": registry_entry["sources"]
            })
    
    return merged_concepts, duplicate_report, name_duplicates, uuid_registry

def update_answer_uuids(merged_concepts, uuid_registry):
    """Update answer UUIDs to match chosen concept UUIDs"""
    # Create UUID mapping - all UUIDs should already be unique now
    # But we still need to map old answer UUIDs to existing concept UUIDs
    
    # Create a set of all valid UUIDs in our merged concepts
    valid_uuids = {concept["uuid"] for concept in merged_concepts}
    
    # Update answer UUIDs in coded concepts
    for concept in merged_concepts:
        if concept.get("dataType") == "Coded" and "answers" in concept:
            updated_answers = []
            for answer in concept["answers"]:
                answer_uuid = answer.get("uuid")
                # Only keep answers that reference valid concept UUIDs
                if answer_uuid in valid_uuids:
                    updated_answers.append(answer)
                else:
                    # Try to find the correct UUID for this answer name
                    answer_name = answer.get("name", "")
                    for merged_concept in merged_concepts:
                        if merged_concept.get("name") == answer_name:
                            answer["uuid"] = merged_concept["uuid"]
                            updated_answers.append(answer)
                            break
                    # If we can't find a matching concept, keep the original answer
                    # (it might be a concept that's not in our merged set)
                    if answer not in updated_answers:
                        updated_answers.append(answer)
            
            concept["answers"] = updated_answers
    
    return merged_concepts

def main():
    print("Starting concept merge process with UUID deduplication...")
    
    # Load concepts from all organizations
    org_concepts = load_concepts_from_orgs()
    
    if not org_concepts:
        print("No concepts found to merge!")
        return
    
    print(f"\nProcessing concepts from {len(org_concepts)} organizations...")
    
    # Merge concepts and identify duplicates
    merged_concepts, uuid_duplicates, name_duplicates, uuid_registry = merge_concepts(org_concepts)
    
    print(f"Found {len(merged_concepts)} unique concepts (by UUID)")
    print(f"Found {len(uuid_duplicates)} concepts with multiple names/sources")
    print(f"Found {len(name_duplicates)} concept names with multiple UUIDs")
    
    # Update answer UUIDs to match chosen concept UUIDs
    merged_concepts = update_answer_uuids(merged_concepts, uuid_registry)
    
    # Create output directory if it doesn't exist
    os.makedirs("output", exist_ok=True)
    
    # Write merged concepts.json
    with open("output/concepts.json", 'w', encoding='utf-8') as f:
        json.dump(merged_concepts, f, ensure_ascii=False, indent=2)
    
    print(f"Created output/concepts.json with {len(merged_concepts)} concepts")
    
    # Write comprehensive duplicate report
    duplicate_report = {
        "summary": {
            "total_unique_concepts": len(merged_concepts),
            "concepts_with_multiple_names": len(uuid_duplicates),
            "concept_names_with_multiple_uuids": len(name_duplicates)
        },
        "uuid_duplicates": uuid_duplicates,
        "name_duplicates": name_duplicates
    }
    
    with open("output/duplicate_concept_report.json", 'w', encoding='utf-8') as f:
        json.dump(duplicate_report, f, ensure_ascii=False, indent=2)
    
    print(f"Created output/duplicate_concept_report.json")
    
    # Print summary
    print(f"\nSummary:")
    print(f"- Total unique concepts (by UUID): {len(merged_concepts)}")
    print(f"- Concepts with multiple names: {len(uuid_duplicates)}")
    print(f"- Concept names with multiple UUIDs: {len(name_duplicates)}")
    total_concepts = sum(len(concepts) for concepts in org_concepts.values())
    print(f"- Original total concepts across all orgs: {total_concepts}")
    print(f"- Concepts deduplicated: {total_concepts - len(merged_concepts)}")

if __name__ == "__main__":
    main()