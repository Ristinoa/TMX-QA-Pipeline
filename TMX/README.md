# TMX Duplicate Testing Suite for Localization Engineering

This archive contains 4 TMX 1.4 sample files designed to test TM deduplication, cleaning, and QA scripts:

1. `01_exact_duplicates_en-es.tmx`
   - **Scenario:** Identical source and target `<seg>` text across different `tuid`, `creationdate`, and `creationid` attributes.
   - **Goal:** Safely merge/deduplicate while preserving the newest timestamp or preferred metadata.

2. `02_conflicting_targets_en-de.tmx`
   - **Scenario:** Identical source `<seg>` text mapped to different target translations (e.g., Junior Translator vs. Lead Reviewer).
   - **Goal:** Flag conflicts for linguistic review or auto-resolve using `creationdate` / `creationid` priority rules.

3. `03_edge_cases_tags_whitespace_en-fr.tmx`
   - **Scenario:** Near-duplicates caused by casing (`cancel` vs `Cancel`), trailing spaces, mismatched inline tag wrappers (`<ph>` vs `<bpt>/<ept>`), and locale codes (`en-US` vs `en-GB`).
   - **Goal:** Test text normalization and tag-stripping logic before hashing segments.

4. `04_master_dirty_tm_en-ja.tmx`
   - **Scenario:** A realistic "dirty" TM combining exact duplicates, conflicting targets, whitespace noise, and clean entries.
   - **Goal:** End-to-end pipeline benchmark.
