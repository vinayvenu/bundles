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

def choose_best_concept_for_name(concepts_with_same_name):
    """Choose the best concept definition for a given name"""
    # Prioritize concepts with more complete information
    # 1. Coded concepts over NA concepts
    # 2. Concepts with answers over those without
    # 3. First occurrence as tiebreaker
    
    scored_concepts = []
    for concept in concepts_with_same_name:
        score = 0
        
        # Prefer coded concepts
        if concept.get("dataType") == "Coded":
            score += 100
        
        # Prefer concepts with answers
        if "answers" in concept and len(concept.get("answers", [])) > 0:
            score += 50
        
        # Prefer concepts with more complete data
        if concept.get("active") is not None:
            score += 10
        
        # Add concept itself to track
        scored_concepts.append((score, concept))
    
    # Sort by score (descending) and return the best concept
    scored_concepts.sort(key=lambda x: x[0], reverse=True)
    return scored_concepts[0][1]

def create_name_to_uuid_mapping(org_concepts):
    """Create mapping from concept name to chosen UUID, handling conflicts intelligently"""
    name_registry = defaultdict(list)  # name -> [concepts]
    
    # Collect all concepts by name
    for org_name, concepts in org_concepts.items():
        for concept in concepts:
            concept_name = concept.get("name", "")
            if concept_name:
                # Add organization info to concept for tracking
                concept_with_org = concept.copy()
                concept_with_org["_source_org"] = org_name
                name_registry[concept_name].append(concept_with_org)
    
    # Choose best concept for each name and create mapping
    name_to_chosen_uuid = {}
    all_uuid_mappings = {}  # old_uuid -> chosen_uuid
    standardization_details = []
    
    for concept_name, concepts in name_registry.items():
        if len(concepts) == 1:
            # No conflict, use the single concept
            chosen_concept = concepts[0]
            chosen_uuid = chosen_concept["uuid"]
            name_to_chosen_uuid[concept_name] = chosen_uuid
            all_uuid_mappings[chosen_uuid] = chosen_uuid
        else:
            # Multiple concepts with same name - choose best one
            chosen_concept = choose_best_concept_for_name(concepts)
            chosen_uuid = chosen_concept["uuid"]
            name_to_chosen_uuid[concept_name] = chosen_uuid
            
            # Map all UUIDs for this name to the chosen UUID
            all_uuids = [c["uuid"] for c in concepts]
            for uuid in all_uuids:
                all_uuid_mappings[uuid] = chosen_uuid
            
            # Track standardization details
            standardization_details.append({
                "concept_name": concept_name,
                "all_uuids": all_uuids,
                "chosen_uuid": chosen_uuid,
                "chosen_concept": {
                    "dataType": chosen_concept.get("dataType"),
                    "active": chosen_concept.get("active"),
                    "has_answers": len(chosen_concept.get("answers", [])) > 0,
                    "source_org": chosen_concept.get("_source_org")
                },
                "all_concepts": [
                    {
                        "uuid": c["uuid"],
                        "dataType": c.get("dataType"),
                        "active": c.get("active"),
                        "has_answers": len(c.get("answers", [])) > 0,
                        "source_org": c.get("_source_org")
                    } for c in concepts
                ]
            })
    
    return name_to_chosen_uuid, all_uuid_mappings, standardization_details

def create_standardized_concepts(org_concepts, name_to_chosen_uuid, all_uuid_mappings):
    """Create the final standardized concepts list"""
    chosen_concepts = {}  # chosen_uuid -> concept
    
    # First pass: collect chosen concepts
    for org_name, concepts in org_concepts.items():
        for concept in concepts:
            concept_name = concept.get("name", "")
            concept_uuid = concept.get("uuid", "")
            
            if not concept_name or not concept_uuid:
                continue
            
            chosen_uuid = name_to_chosen_uuid.get(concept_name)
            if chosen_uuid and concept_uuid == chosen_uuid:
                # This is the chosen concept for this name
                chosen_concepts[chosen_uuid] = concept.copy()
    
    # Second pass: update answer UUIDs in coded concepts
    for concept in chosen_concepts.values():
        if concept.get("dataType") == "Coded" and "answers" in concept:
            updated_answers = []
            for answer in concept["answers"]:
                answer_uuid = answer.get("uuid")
                answer_name = answer.get("name", "")
                
                # Update answer UUID to use standardized UUID
                if answer_name in name_to_chosen_uuid:
                    answer["uuid"] = name_to_chosen_uuid[answer_name]
                elif answer_uuid in all_uuid_mappings:
                    answer["uuid"] = all_uuid_mappings[answer_uuid]
                
                updated_answers.append(answer)
            
            concept["answers"] = updated_answers
    
    return list(chosen_concepts.values())

def main():
    print("Starting full concept standardization...")
    print("This will choose one UUID per concept name and update all references.")
    
    # Load concepts from all organizations
    org_concepts = load_concepts_from_orgs()
    
    if not org_concepts:
        print("No concepts found to merge!")
        return
    
    print(f"\nProcessing concepts from {len(org_concepts)} organizations...")
    
    # Create name-to-UUID mapping and choose best concepts
    name_to_chosen_uuid, all_uuid_mappings, standardization_details = create_name_to_uuid_mapping(org_concepts)
    
    print(f"Found {len(name_to_chosen_uuid)} unique concept names")
    print(f"Created {len(all_uuid_mappings)} UUID mappings")
    print(f"Standardized {len(standardization_details)} concept names with conflicts")
    
    # Create standardized concepts
    standardized_concepts = create_standardized_concepts(org_concepts, name_to_chosen_uuid, all_uuid_mappings)
    
    print(f"Generated {len(standardized_concepts)} standardized concepts")
    
    # Create output directory
    os.makedirs("output", exist_ok=True)
    
    # Write standardized concepts.json
    with open("output/concepts.json", 'w', encoding='utf-8') as f:
        json.dump(standardized_concepts, f, ensure_ascii=False, indent=2)
    
    print(f"Created output/concepts.json with {len(standardized_concepts)} concepts")
    
    # Write comprehensive standardization report
    report = {
        "summary": {
            "total_organizations": len(org_concepts),
            "total_original_concepts": sum(len(concepts) for concepts in org_concepts.values()),
            "unique_concept_names": len(name_to_chosen_uuid),
            "final_standardized_concepts": len(standardized_concepts),
            "concept_names_with_conflicts": len(standardization_details),
            "total_uuid_mappings": len(all_uuid_mappings)
        },
        "standardization_strategy": {
            "description": "Choose one UUID per concept name based on concept quality",
            "selection_criteria": [
                "1. Prefer Coded concepts over NA concepts",
                "2. Prefer concepts with answer options",
                "3. Prefer concepts with complete metadata",
                "4. Use first occurrence as tiebreaker"
            ]
        },
        "uuid_mappings": {
            uuid: chosen_uuid for uuid, chosen_uuid in all_uuid_mappings.items() 
            if uuid != chosen_uuid  # Only show actual mappings
        },
        "standardization_details": standardization_details
    }
    
    with open("output/concept_standardization_report.json", 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"Created output/concept_standardization_report.json")
    
    # Print summary
    print(f"\nStandardization Summary:")
    print(f"- Original concepts across all orgs: {report['summary']['total_original_concepts']}")
    print(f"- Unique concept names: {report['summary']['unique_concept_names']}")
    print(f"- Final standardized concepts: {report['summary']['final_standardized_concepts']}")
    print(f"- Concept names with conflicts resolved: {report['summary']['concept_names_with_conflicts']}")
    print(f"- Total concepts deduplicated: {report['summary']['total_original_concepts'] - report['summary']['final_standardized_concepts']}")
    
    # Show some examples of standardization
    if standardization_details:
        print(f"\nExample standardizations:")
        for i, detail in enumerate(standardization_details[:5]):
            print(f"  {i+1}. '{detail['concept_name']}': {len(detail['all_uuids'])} UUIDs -> 1 UUID")
            print(f"     Chosen: {detail['chosen_uuid']} ({detail['chosen_concept']['dataType']}, {detail['chosen_concept']['source_org']})")

if __name__ == "__main__":
    main()