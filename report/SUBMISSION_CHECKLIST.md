# Submission Checklist

## Current Submission Status

- Code link has been filled in both final reports:
  [https://github.com/hmmm42/cg-pj3-risk-aware-memory-2026](https://github.com/hmmm42/cg-pj3-risk-aware-memory-2026)
- Team contribution has been filled with names, student IDs, and concrete work division.
- The English report includes the required sections from the course slides: abstract, introduction, related work, method, experimental results, and conclusion.
- The final PDF is exported with the official ICLR 2026 LaTeX style files.

## Recommended Final Deliverables

- Report:
  - `report/REPORT_FINAL_EN.md`
  - `report/REPORT_FINAL_ZH.md`
- Showcase guide:
  - `report/SHOWCASE_SELECTION.md`
- PPT:
  - `deliverables/PJ3_RiskAware_Memory_Final_Ark.pptx`

## High-Score Rerun Checklist

1. Run `python src/main.py --image-provider ark --prompt-file data/prompts.json --max-variants 2 --dry-run --run-name final_12x2_memory_current_dryrun`
2. Run `python src/main.py --image-provider ark --check-provider`
3. Confirm the selected Seedream model service is activated in the provider console
4. Run `python src/main.py --image-provider ark --prompt-file data/prompts.json --limit 1 --max-variants 2 --run-name pilot_ark_memory_current`
5. Run `python src/main.py --image-provider ark --prompt-file data/prompts.json --max-variants 2 --run-name final_12x2_memory_current`
6. Fill `results/final_12x2_memory_current/manual_review.csv`
7. Update the report and PPT with the new full memory-current result

## Suggested Export Order

1. Finalize team info and code link
2. Convert the English report to PDF
3. Add final comparison images from the selected showcase cases
4. Zip `PDF + PPT` for submission
