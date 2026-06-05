# PJ3: Risk-Aware Multi-Agent Prompt Optimization with Lightweight Memory

This project is our `Agent + Computer Graphics` course project.  
The goal is not to train a new image model, but to build an agentic workflow that makes text-to-image generation more controllable on semantically risky prompts.

Code link: [https://github.com/hmmm42/cg-pj3-risk-aware-memory-2026](https://github.com/hmmm42/cg-pj3-risk-aware-memory-2026)

In one sentence:

`raw prompt -> parse risks -> recall memory -> rewrite prompt -> generate image -> compare with baseline`

## What This Project Does

The system tries to improve text-to-image generation on prompts that are easy to get wrong, such as:

- multiple subjects in one scene
- wrong attribute binding
- unclear spatial relations
- important objects becoming unreadable
- indoor/outdoor boundary mistakes
- realism-sensitive scenes like Moon-Earth scale

We implemented:

- a `ParserAgent` that detects likely prompt failure modes
- a `MemoryAgent` that recalls previously useful correction strategies
- a `RewriterAgent` that adds targeted constraints to the original prompt
- a `GeneratorAgent` that supports switchable image providers, with Volcengine Ark Seedream as the final experiment backend
- an `EvaluatorAgent` plus `manual_review.csv` for output comparison

## Final Project Status

What is already done:

- core `risk-aware` pipeline implemented
- lightweight memory module implemented
- main `12 x 2` experiment completed
- memory follow-up validation completed
- final report drafts completed in English and Chinese
- final defense PPT completed

Main result:

- full `12 x 2` experiment
- `Risk-aware + memory preferred: 9`
- `Baseline preferred: 3`

Interpretation:

- the method is not universally better
- it is most useful on semantically risky prompts
- the memory layer helps when the right historical pattern is recalled

## Project Structure

```text
PJ3/
|- src/                             # Core code
|  |- main.py                       # Project entry
|  |- config.py                     # Paths and runtime config
|  `- agents/
|     |- base.py                    # Shared dataclasses / result objects
|     |- parser.py                  # Prompt parsing + risk detection
|     |- memory.py                  # Lightweight memory recall
|     |- rewriter.py                # Risk-aware prompt rewriting
|     |- generator.py               # provider-switchable image generation
|     `- evaluator.py               # Heuristic scoring / organization
|
|- data/                            # Input prompts and memory store
|  |- prompts.json                  # Final 12-prompt benchmark
|  |- prompts_memory_subset.json    # 6-prompt memory subset
|  |- prompts_fix_subset.json       # 4-prompt refinement subset
|  `- strategy_memory.json          # Reusable correction strategies
|
|- results/                         # Experiment outputs
|  |- final_12x2/                   # Main full experiment
|  |- memory_subset_6x2/            # Memory follow-up validation
|  |- fix_subset_4x2_v2/            # Post-fix validation subset
|  |- p02_fix_v3/                   # Final focused p02 validation
|  `- ...                           # Other smoke tests / pilots
|
|- report/                          # Report materials
|  |- REPORT_FINAL_EN.md            # Final English report
|  |- REPORT_FINAL_ZH.md            # Final Chinese report
|  |- SHOWCASE_SELECTION.md         # Suggested visual showcase cases
|  `- SUBMISSION_CHECKLIST.md       # Final submission checklist
|
|- deliverables/
|  |- REPORT_FINAL_EN.pdf
|  `- PJ3_RiskAware_Memory_Final_Ark.pptx
|
|- Project3说明_2026.pptx           # Course requirement slides
`- README.md
```

## Core Files To Know

- Project entry:
  [main.py](src/main.py)
- Risk detection:
  [parser.py](src/agents/parser.py)
- Memory module:
  [memory.py](src/agents/memory.py)
- Prompt rewriting:
  [rewriter.py](src/agents/rewriter.py)
- Final prompt set:
  [prompts.json](data/prompts.json)
- Memory store:
  [strategy_memory.json](data/strategy_memory.json)
- Main experiment results:
  `results/final_12x2_memory_current`
- Final report:
  [REPORT_FINAL_EN.md](report/REPORT_FINAL_EN.md)
- Final PPT:
  [PJ3_RiskAware_Memory_Final_Ark.pptx](deliverables/PJ3_RiskAware_Memory_Final_Ark.pptx)

## How The Pipeline Works

### 1. Parse

`parser.py` analyzes the input prompt and assigns risk labels such as:

- `multi_subject_confusion`
- `attribute_binding_error`
- `interaction_object_ambiguity`
- `spatial_relation_ambiguity`
- `celestial_scale_realism_error`
- `indoor_outdoor_boundary_ambiguity`
- `style_content_conflict`

### 2. Recall Memory

`memory.py` looks into [strategy_memory.json](data/strategy_memory.json) and tries to reuse successful past fixes.

Example memory types:

- indoor rain should stay outside
- Earth should not dominate the lunar sky
- chessboard should remain physical, not holographic
- umbrella or lantern should stay visible and attached to the correct subject

### 3. Rewrite Prompt

`rewriter.py` keeps the original prompt as baseline and builds a risk-aware version by adding concise constraints.

### 4. Generate

`generator.py` sends the prompt to the selected image provider and saves generated images plus raw responses.

### 5. Evaluate

`evaluator.py` gives heuristic organization, but final judgment comes from human review in `manual_review.csv`.

## How To Run

### 1. Set API key

Required for real image generation:

```powershell
$env:ARK_API_KEY="your_ark_api_key_here"
```

Final experiment backend:

```powershell
$env:PJ3_IMAGE_PROVIDER="ark"
$env:ARK_IMAGE_MODEL="doubao-seedream-5-0-260128"
$env:PJ3_IMAGE_SIZE="2048x2048"
```

The default provider is already `ark`, using Volcengine Ark Seedream. Real generation fails fast if the selected provider is not configured or the image API fails. Mock outputs are only allowed when `--allow-mock-generation` is passed explicitly.

Check the selected provider before the final run:

```powershell
python src\main.py --check-provider
```

Note: `--check-provider` verifies key and provider configuration only. Before the final experiment, also make sure the selected Seedream model service is activated in the Volcengine Ark console.

### 2. Run a single prompt

```powershell
python src\main.py --prompt "A red fox reading a book in a rainy cafe, watercolor illustration"
```

### 3. Preview the final experiment plan

```powershell
python src\main.py --image-provider ark --prompt-file data\prompts.json --max-variants 2 --dry-run --run-name final_12x2_memory_current_dryrun
```

### 4. Run a small real-image test

```powershell
python src\main.py --image-provider ark --prompt-file data\prompts.json --limit 4 --max-variants 2 --run-name pilot_4x2_memory_current
```

### 5. Run the full memory-current experiment

```powershell
python src\main.py --image-provider ark --prompt-file data\prompts.json --max-variants 2 --run-name final_12x2_memory_current
```

## Important Result Folders

### Main experiment

- `results/final_12x2_memory_current`

This is the most important experiment.  
It contains the full benchmark and the main human-reviewed result.

### Memory subset

- [memory_subset_6x2](results/memory_subset_6x2)

This is the memory follow-up validation.

### Post-fix validation

- [fix_subset_4x2_v2](results/fix_subset_4x2_v2)

This checks the improved parser / rewriter after implementation bugs were fixed.

### Final focused case

- [p02_fix_v3](D:\academy\junior\spring\computer graphics\pj\PJ3\results\p02_fix_v3)

This is the final focused validation for the lunar chess scene.

## Reports And Submission Files

Final report materials:

- English report:
  [REPORT_FINAL_EN.md](D:\academy\junior\spring\computer graphics\pj\PJ3\report\REPORT_FINAL_EN.md)
- Chinese report:
  [REPORT_FINAL_ZH.md](D:\academy\junior\spring\computer graphics\pj\PJ3\report\REPORT_FINAL_ZH.md)
- Showcase guide:
  [SHOWCASE_SELECTION.md](D:\academy\junior\spring\computer graphics\pj\PJ3\report\SHOWCASE_SELECTION.md)
- Submission checklist:
  [SUBMISSION_CHECKLIST.md](D:\academy\junior\spring\computer graphics\pj\PJ3\report\SUBMISSION_CHECKLIST.md)

Final PPT:

- [PJ3_RiskAware_Memory_Final_Ark.pptx](deliverables/PJ3_RiskAware_Memory_Final_Ark.pptx)

## Recommended Reading Order

If you want to understand the project quickly, read in this order:

1. `README.md`
2. `deliverables/PJ3_RiskAware_Memory_Final_Ark.pptx`
3. `report/REPORT_FINAL_EN.md`
4. `results/final_12x2_memory_current`
5. `src/main.py` + `src/agents/parser.py` + `src/agents/rewriter.py` + `src/agents/memory.py`
