# TMX Deviation QA

### Designed by A.J. Ristino, implemented by GitHub Copilot

## REQUIREMENTS

All required libraries for install can be found in requirements.txt

## USAGE:

Python 3.11+ CLI for reporting exact duplicates and possible TMX deviations without modifying inputs.

```bash
# 1. Batch scan a directory and output a CSV report
python3 -m src.main --input TMX/ --report data/output/report.csv

# 2. Scan a single dirty TMX file and output a JSON report
python3 -m src.main --input TMX/04_master_dirty_tm_en-ja.tmx --report data/output/report.json --format json

# 3. Scan edge cases with locale normalization enabled
python3 -m src.main --input TMX/03_edge_cases_tags_whitespace_en-fr.tmx --report data/output/report.csv --normalize-locales
```

```pwsh
python -m src.main --input TMX\ --report data\output\report.csv
python -m src.main --input TMX\04_master_dirty_tm_en-ja.tmx --report data\output\report.json --format json
python -m src.main --input TMX\03_edge_cases_tags_whitespace_en-fr.tmx --report data\output\report.csv --normalize-locales
```

Reports contain `id`, `severity`, `file`, `key or segment`, `source excerpt`, `target excerpt`, and `message`.

Exit codes:
- `0`: no deviations reported
- `1`: deviations reported
- `2`: input or CLI error

To view report output in console output:

```bash
python3 printReport.py
```

```pwsh
python printReport.py
```

printReport.py is a simple script that prints out whatever is located at "data/output/report.csv" into the terminal output to more readily display the terminal output.

## DEVELOPMENT & AI Tooling

The process for developing this project mainly consisted of three different components:

1. Schematic design & Planning
2. Schematic & test data production
3. Implementation, proof of concept, and version control

AI was primarily involved in the first and second steps, where its raw processing power and
domain knowledge of coding, the TMX file format, and implementing QA pipelines simplified
producing an in-depth, high-quality set of instructions.

### 1. Schematic design and planning

I wrote an original schematic detailing the functionality I wanted out of this pipeline:

1. Ability to validate sets of files
2. Robustness against edge-cases (ex: extra whitespace)
    a. To catch internationalization errors
    b. To catch translation errors between source and translation segments
3. Availabiltiy of functionality outside of the project folder
    a. If it's a QA pipeline, it should be callable from a different environment
4. CLI activation (non-user interface)
    a. I didn't want this to be over-complicated, more of a back-end tool I could use for
       other experiments I may choose to perform later

After writing my own schematic, I submitted it to my MIIS gemini account to troubleshoot
potential avenues for accomplishing this. After some back-and-forth on implementation
strategy and test dataset production. I settled on the architecture in this project.

### 2. Schematic and test dataset production

This part was pretty straightforward -- I use a Mac, so I relied on Gemini to produce four
TMX files to use to validate the system. The TMX files can be found in the TMX/ folder within
this repo. In addition, I instructed Gemini to produce .md shcematic formatted for best use
by a GitHub Copilot agent. That instructions file can be found in the Instructions/ folder.

### 3. Implementation, proof of concept, and version control

Here's the Human-in-the-loop part of this project. I passed off the schematic to my GitHub
Copilot agent and it produced the architecture of this entire folder. The commands worked
exactly as intended, and produce an output .csv file that can be found in data/output/ under
report.csv (also available as a .json file). 

There are six (6) python files in the /src/ folder. Each one of them performs a specific
task within the architecture of this pipelines.

** __init__.py

This file means that the entirety of the /src folder can be imported just like a python 
library using "import from src/" statements in external python files -- making the name of
this entire project "l10nToolkit" accurate to its intended purpose

For user purposes (and also the purpose of this assignment), since VSCode (the IDE I used 
to implement all of this) doesn't have native functionality to view .csv files, I coded in
my own script 'printReport.py' that prints out the .csv report in the terminal.

** main.py 

This is the entry point for the CLI, this is the file that parses command-line arguments
like (--input, --report, --format, --normalize-locales), validates paths, finds the TMX
files to perform operations on, activates the pipeline, and sets exit codes (0 for clean, 1
if issues are found, 2 on input/parse errors).

** parser.py

Reads a .tmx TMX file and extracts translation units (<tu>) into a structured data class
(TranslationUnit) containing metadata, source/target launches, raw XML segments, and
plain text.

** normalizer.py

Helper functions to standardize text (otherwise everything breaks) and locale tags.

** analyzer.py

Compares all TranslationUnit datatype objects using the tools in normalizer.py to flag three
types of isses as ReportRow projects: exact duplicates (info), identically normalized
sources with conflicting target translations (high), and normalized source matches that
differ in casing, inline whitespace, inline tags, or locale (warning).

** reporter.py

Saves the resulting ReportRow as both a formatted .csv file, or a .json file.








