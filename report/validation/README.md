# AccessCatalog v2 validation

The report compiles without running any code. The application files are in the separate AccessCatalog v2 project.

## Reproduction

Run the commands in section 13 from the application root. To reproduce the three search workloads, copy measure.py into that directory and run python measure.py. The script creates the synthetic catalog in a temporary directory, checks result counts and prints a JSON object. The source counts use the seven production files identified in section 11. Each workload has ten warmups and 100 recorded calls. Hardware and load affect timings.

## Evidence sources

- measure.json, browser.txt, pytest.txt and model.txt record the local v2 checks for this report. The browser ran on Windows with G6_BROWSER=chrome.
- benchout.json records the earlier single-hit benchmark. It is retained for comparison.
- g6-accessibility.md and the three policy logs come from the supplied application archive. The browser environments differ between the supplied macOS record and the Windows rerun.
