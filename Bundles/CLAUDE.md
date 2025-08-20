# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is a healthcare data management bundles repository containing configuration data for multiple healthcare organizations using the Avni platform. Each organization has its own bundle directory with standardized JSON configuration files for forms, programs, concepts, and other healthcare workflow components.

## Architecture

### Bundle Structure
Each organization bundle follows this standardized structure:
- `concepts.json` - Healthcare concepts and data elements with UUIDs
- `forms/` - JSON form definitions for encounters, enrollments, and registrations
- `programs.json` - Healthcare program definitions (ANC, TB, Family Planning, etc.)
- `encounterTypes.json` - Types of healthcare encounters
- `subjectTypes.json` - Individual and household registration types
- `translations/` - Localization files (en.json, hi_IN.json, etc.)
- `extensions/` - Custom UI extensions and assets
- `reportCard.json` - Report configurations
- `messageRule.json` - Business rules and validations

### Organizations
Active bundles include:
- **Ashwini** - Comprehensive healthcare with maternal health, chronic disease management
- **Gram Seva Trust** - Community health screening and disease management
- **JSCS** - Sickle cell screening and maternal health programs
- **MLD Trust UAT** - Malnutrition tracking and child health
- **Saaras Foundation UAT** - Social schemes and ICDS programs
- **cini** - Education-focused programs with school monitoring
- **srijanprototype** - Agricultural programs and farmer management

## Development Commands

### UUID Standardization
```bash
python3 standardize_uuids_inplace.py
```
Standardizes UUIDs across bundles using the unified concept mapping. Updates concepts.json and all forms in each bundle directory.

### Data Validation
No automated testing framework is present. Manual validation should be done by:
1. Checking JSON syntax validity
2. Verifying UUID references between files
3. Ensuring form-concept mappings are correct

## Key Concepts

### UUID Management
- Each healthcare concept has a unique UUID that must be consistent across bundles
- The `standardize_uuids_inplace.py` script maintains UUID consistency using mapping files
- UUIDs are referenced throughout forms, concepts, and program definitions

### Form Types
- `IndividualProfile` - Individual registration forms
- `Household` - Household registration forms
- `ProgramEnrolment` - Program enrollment forms
- `ProgramEncounter` - Program follow-up encounters
- `Encounter` - General healthcare encounters
- `ProgramExit` - Program exit forms

### Healthcare Workflows
Forms are organized by healthcare programs (ANC, TB, Family Planning, etc.) with enrollment, follow-up encounters, and exit workflows. Each organization customizes these workflows based on their specific healthcare delivery model.