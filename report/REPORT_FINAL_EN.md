# Risk-Aware Multi-Agent Prompt Optimization with Lightweight Memory for Text-to-Image Generation

Code link: [https://github.com/hmmm42/cg-pj3-risk-aware-memory-2026](https://github.com/hmmm42/cg-pj3-risk-aware-memory-2026)

## Abstract

This project studies how to make text-to-image generation more controllable through an agentic prompt optimization workflow. Instead of directly sending a raw prompt to an image model, the system first parses the prompt, detects likely failure modes, optionally recalls reusable correction strategies from a lightweight memory store, rewrites the prompt with targeted constraints, and then generates images for comparison with a baseline branch. The implemented system includes a rule-based `ParserAgent`, a `MemoryAgent` backed by a small strategy library, a risk-aware `RewriterAgent`, a provider-switchable image generation backend, and a human review pipeline. We designed a 12-prompt benchmark to cover multiple visual risks, including multi-subject confusion, attribute binding errors, spatial ambiguity, interaction-object ambiguity, indoor-outdoor boundary ambiguity, and celestial scale realism. In the completed `12 x 2` main experiment, we generated one baseline image and one risk-aware image for each prompt and manually reviewed all outputs. Human evaluation preferred the risk-aware + memory result on 9 prompts and the baseline on 3 prompts in the final memory-current experiment. The project shows that risk-aware prompt optimization is a useful structured method for semantically fragile prompts, while lightweight memory turns successful fixes into reusable strategy snippets. Code and selected experimental artifacts are available at [https://github.com/hmmm42/cg-pj3-risk-aware-memory-2026](https://github.com/hmmm42/cg-pj3-risk-aware-memory-2026).

## 1. Introduction

Text-to-image models can produce impressive images, but they remain unreliable on prompts with multiple entities, coupled attributes, explicit spatial relations, strong style requests, or action-critical objects. Common failures include:

- subject merging or missing subjects,
- wrong color or accessory binding,
- distorted spatial relations,
- over-stylization that hurts semantic fidelity,
- weak or abstract interaction objects such as books, lanterns, umbrellas, and chessboards,
- and physically implausible scene details such as rain leaking into an indoor cafe or an oversized Earth in a Moon scene.

For this course project, the goal is not to train a new model. The goal is to design an `Agent + Computer Graphics` workflow that makes generation more interpretable and more controllable. We therefore focus on prompt optimization, error analysis, and reusable strategy design.

## 2. Related Work

This project is related to three lines of work discussed in the course.

First, recent agent-based graphics systems use planning, decomposition, feedback, and tool calls to make visual generation more controllable. Course examples such as GenPilot, Paper2Poster, LL3M, and AniMaker show that agent workflows can improve generation by turning a broad visual task into smaller reasoning or editing steps.

Second, prompt optimization and prompt rewriting methods improve image generation without retraining the image model. Our work follows this practical direction, but focuses on interpretable visual failure modes rather than generic prompt embellishment.

Third, memory-augmented agents reuse prior successful behaviors. Our memory module is deliberately lightweight: it stores explicit correction strategies for recurring image-generation failures, such as indoor rain leakage, incorrect object ownership, and unrealistic Moon-Earth scale.

## 3. Main Contributions

This project contributes four concrete ideas.

1. `Risk-aware multi-agent prompt optimization`
   The system predicts prompt-level risk labels before rewriting, so the optimized branch is driven by likely failure modes instead of using one generic rewrite template.

2. `Failure-driven targeted constraint refinement`
   When a generated image exposes a recurring failure, we convert that observation into a new risk label or a more specific rewriting rule. This makes error analysis part of the method itself.

3. `Lightweight memory-based strategy reuse`
   We implement a small memory store that records previously useful correction strategies and recalls them when a new prompt matches similar risks, objects, or relations.

4. `Object-aware and realism-aware control`
   The system adds targeted controls for interaction-critical objects and realism-sensitive scenes, such as chessboards, umbrellas, books, floating lanterns, indoor-outdoor weather boundaries, and Moon-Earth scale realism.

These contributions move the project beyond simple API prompting and turn it into a method-oriented course project with a clear originality claim.

## 4. Method

### 4.1 Pipeline

The final pipeline is:

`raw prompt -> parse -> detect risks -> recall memory -> rewrite -> generate -> evaluate -> human review`

Its main modules are:

- `ParserAgent`: extracts prompt structure and predicts risk labels,
- `MemoryAgent`: recalls reusable guidance from a lightweight strategy store,
- `RewriterAgent`: builds baseline and risk-aware prompt variants,
- `GeneratorAgent`: renders images through the selected image provider,
- `EvaluatorAgent`: provides lightweight heuristic organization,
- `manual_review.csv`: supports final human judgment.

### 4.2 Risk Labels

The current system uses the following risk categories:

- `multi_subject_confusion`
- `attribute_binding_error`
- `interaction_object_ambiguity`
- `spatial_relation_ambiguity`
- `celestial_scale_realism_error`
- `indoor_outdoor_boundary_ambiguity`
- `style_content_conflict`
- `detail_under_specification`

These labels are generated by explicit heuristics rather than an LLM parser, but they are already sufficient to support targeted rewriting behavior.

### 4.3 Risk-Aware Rewriting

The baseline prompt is kept unchanged for comparison. The optimized branch adds explicit controls tied to the detected risks. Typical controls include:

- keeping multiple subjects visible and distinct,
- preventing colors, props, or actions from being swapped across subjects,
- preserving front/back, above/below, and side-by-side geometry,
- keeping action-defining objects readable and grounded,
- constraining Earth size in Moon scenes,
- and keeping rain outside indoor scenes unless otherwise requested.

### 4.4 Lightweight Memory Module

To avoid treating each corrected failure as an isolated patch, we add a lightweight memory module. The memory store contains reusable strategy entries, each with matching conditions such as risk labels, keywords, interaction objects, or spatial relations. When a new prompt is parsed, the `MemoryAgent` recalls matching entries and injects their guidance into the rewritten prompt.

The current memory is intentionally lightweight: it is a compact explicit strategy library rather than a learned long-term memory system. Its purpose is to demonstrate interpretable strategy reuse across prompts.

## 5. Implementation

### 5.1 Dataset

We designed a 12-prompt benchmark in [data/prompts.json](data/prompts.json). The prompts are chosen to cover risk categories rather than to maximize aesthetic diversity. The set includes:

- multi-subject interaction prompts,
- attribute-binding prompts,
- spatial-relation prompts,
- indoor scenes,
- poster-like prompts,
- advertisement layouts,
- and celestial scenes requiring physical plausibility.

### 5.2 Backend

The project uses a provider-switchable image generation backend. The final memory-current experiment is configured for Volcengine Ark Seedream through `ARK_API_KEY`, `PJ3_IMAGE_PROVIDER=ark`, and `ARK_IMAGE_MODEL=doubao-seedream-5-0-260128`.

### 5.3 Memory Store

The lightweight memory is stored in [strategy_memory.json](data/strategy_memory.json). Each entry includes:

- an `entry_id`,
- a short description,
- a reusable guidance snippet,
- and trigger conditions such as risk labels, keywords, interaction objects, or relations.

### 5.4 Output Artifacts

Each run exports:

- generated images,
- parse results,
- memory recall traces,
- rewritten prompt variants,
- summary files,
- and human review sheets such as `results/final_12x2_memory_current/manual_review.csv`.

## 6. Experimental Setup

### 6.1 Main Experiment

The main full experiment compares:

- `Baseline`: original prompt
- `Risk-aware`: one targeted rewrite with explicit constraints

Each prompt is evaluated with exactly two variants. The full results are stored in `results/final_12x2_memory_current`.

### 6.2 Evaluation

The automatic evaluator is only heuristic. Final judgment is therefore based on human inspection. For each prompt, we compare:

- semantic correctness,
- object-role grounding,
- spatial layout fidelity,
- and overall scene plausibility.

### 6.3 Pipeline Refinement

Before the final full run, we used smaller follow-up runs to debug memory triggers and prompt wording. Those runs helped us simplify the optimized prompt format and verify memory entries such as lunar Earth-scale control, chessboard realism, umbrella grounding, and lantern visibility. The final reported numbers come from the full memory-current run in `results/final_12x2_memory_current`.

## 7. Results

### 7.1 Main 12x2 Result

Across 12 prompts in the full experiment:

- `Risk-aware + memory preferred`: 9
- `Baseline preferred`: 3

This result shows a clear improvement over direct prompting on the risk-focused benchmark. The method is still not universally better, but it provides strong gains on prompts with high semantic risk.

### 7.2 Strong Success Cases in the Main Experiment

Human review suggests that the risk-aware method is especially helpful when the prompt involves:

- multiple subjects with different roles,
- multiple colors or accessories that must bind correctly,
- action-defining objects that must remain visible,
- explicit spatial relations,
- or physically motivated realism constraints.

Representative success cases:

- `p02`: lunar chess scene
- `p03`: boat beneath crystal arch
- `p04`: robot, umbrella, and cat
- `p07`: cozy bedroom with soft morning light
- `p08`: cyberpunk motorcyclist
- `p09`: young mage with floating lantern
- `p10`: scientist observing a glass sphere
- `p11`: girl with kite and boy with backpack
- `p12`: perfume advertisement

### 7.3 Where Baseline Still Wins

The baseline remains stronger on a smaller set of prompts where the optimized prompt becomes less natural, less atmospheric, or less visually disciplined.

Representative partial or failure cases:

- `p01`: rainy cafe fox
- `p05`: floating tree city
- `p06`: Kyoto travel poster

These results indicate that more explicit control can improve correctness while sometimes weakening elegance, atmosphere, or premium visual finish.

### 7.4 Follow-Up Refinement After Error Analysis

The full `12 x 2` run exposed a real implementation issue: some early rewritten prompts were too mechanical or over-constrained, and some memory triggers were missing. We therefore refined the pipeline in three ways:

- we restored missing triggers for interaction-critical objects such as the floating lantern in `p09`,
- we rewrote the optimized prompt format from a rigid meta-template to a more natural `original prompt + concise constraints` structure,
- and we reduced redundancy between risk guidance, object guidance, and memory guidance.

These changes were first checked through focused follow-up runs and then evaluated in the final full memory-current benchmark.

### 7.5 Lightweight Memory and Focused Validation

The memory module is validated correctly by comparing `risk-aware with memory` against earlier `risk-aware without memory`, not by comparing memory directly against the baseline on unrelated prompts.

The clearest positive follow-up cases are:

- `p02`: the system recalled `mem_lunar_earth_scale` and `mem_chessboard_realism`. After refinement, the optimized result keeps Earth at a more plausible apparent size and restores a more readable physical chessboard.
- `p04`: the system recalled side-by-side binding and umbrella grounding strategies, improving subject pairing and umbrella ownership.
- `p09`: after fixing the recall trigger for floating lantern scenes, the system correctly recalls lantern visibility guidance and produces a more faithful mage-lantern composition than the earlier buggy version.

Mixed or limited cases remain:

- `p01`: boundary control becomes cleaner, but the baseline still feels warmer and more natural as a cafe scene.
- `p05` and `p06`: explicit constraints do not improve the already strong baseline composition and poster design.

The focused refinement results therefore support a more precise conclusion: the memory-enhanced layer is useful when similar historical failure patterns are correctly recalled, and implementation quality matters substantially for whether the added control helps or hurts.

## 8. Case Studies

### 8.1 Indoor-Outdoor Boundary

Prompt: `A red fox reading a book in a rainy cafe, watercolor illustration`

Observed failure:

- rain leakage appeared indoors, making the cafe floor look too wet.

Refinement:

- we introduced `indoor_outdoor_boundary_ambiguity`,
- and required rain to remain outside the cafe unless explicitly requested otherwise.

Outcome:

- the optimized branch improved book visibility and scene control,
- but the baseline still remained more natural and cozy overall.

### 8.2 Celestial Scale Realism

Prompt: `Two astronauts playing chess on the moon under a glowing Earth, cinematic lighting`

Observed failure:

- Earth appeared unrealistically large in the sky.

Refinement:

- we introduced `celestial_scale_realism_error`,
- and constrained Earth to appear as a distant full disk with plausible apparent size.

Outcome:

- the optimized branch corrected the oversized Earth problem.

### 8.3 Chessboard Realism

Same prompt as above.

Observed failure:

- after fixing Earth scale, one optimized version still produced a chessboard that was less realistic than the baseline.

Refinement:

- we strengthened `interaction_object_ambiguity`,
- added object-level chessboard instructions,
- and later reused these rules through memory.

Outcome:

- the refined risk-aware version produced a better chess scene than the earlier version and clearly improved over the problematic baseline rendering.

### 8.4 Attribute Binding

Prompt: `A blue robot holding a yellow umbrella beside a white cat wearing green glasses`

Observed failure:

- the baseline weakened the side-by-side relation and isolated the cat.

Refinement:

- we added stronger side-by-side and object-binding constraints,
- and reused them through memory.

Outcome:

- the optimized version preserved role assignment and prop grounding more faithfully.

## 9. Discussion

The final results support three conclusions.

First, risk-aware prompt optimization is genuinely useful on semantically risky prompts, especially those involving multiple subjects, coupled attributes, spatial relations, and realism-sensitive objects.

Second, more control is not always better. Explicit constraints can improve semantic correctness while reducing atmosphere, spontaneity, or visual polish.

Third, implementation details matter. The focused follow-up runs show that prompt formulation quality, trigger coverage, and guidance deduplication can significantly affect whether the optimization branch helps or over-constrains the image.

## 10. Limitations

The current system still has several limitations:

- the parser is rule-based rather than LLM-driven,
- the automatic evaluator cannot truly read images,
- optimized prompts can still become verbose,
- the test set remains small,
- and the project does not yet prove universal improvement over direct prompting.

Therefore, the project demonstrates a useful and interpretable method, but not a universal replacement for direct prompting.

## 11. Future Work

Possible next steps include:

- replacing the rule-based parser with stronger semantic analysis,
- introducing VLM-based image evaluation,
- compressing prompt length while preserving control,
- adding post-generation self-correction,
- and upgrading the lightweight memory into an automatically updated memory system driven by evaluation feedback.

## 12. Conclusion

This project completed two layers of progress. First, we built and evaluated a full risk-aware prompt optimization pipeline through a `12 x 2` real-image experiment. Second, we implemented a lightweight memory module and validated it through focused follow-up runs after parser and rewriter refinement. The final memory-current experiment ends in a `9:3` preference split in favor of the risk-aware + memory branch, and the more important result is methodological: the system can identify concrete failure modes, turn them into explicit control rules, and reuse effective fixes through a lightweight memory mechanism. This makes the project more than a simple image API wrapper and gives it a clear `Agent + Computer Graphics` research flavor.

## References

- Course slides: [Project3说明_2026.pptx](Project3说明_2026.pptx)
- GenPilot, case study referenced in the course slides
- Paper2Poster, case study referenced in the course slides
- LL3M, case study referenced in the course slides
- AniMaker, case study referenced in the course slides
- Volcengine Ark Seedream image generation documentation used for the final image backend

## Team Contribution

- Guo Yuchen, 23307130413: early project design, problem framing, and core code implementation; helped define the risk-focused 2D generation setting and build the initial workflow direction.
- Qiu Junbo, 23300240028: finalized the system design, coordinated the final image-provider setup and experiment configuration, ran the final Ark experiments, analyzed the results, and integrated the final report.
- Chen Jiazhi, 23307130439: drafted report materials, organized the method and experiment descriptions, and helped refine references and result discussion.
- Wang Zexuan, 23307110265: prepared the presentation deck, selected visual showcase materials, and organized the defense narrative around method innovation and experimental results.
