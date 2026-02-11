# Dataset Scaling Strategy: Path to 1000 Images

## Executive Summary
This document explains how the 7 canonical MemeSpecs enable safe, policy-compliant scaling to ~1000 images for a research-grade educational dataset.

---

## Canonical Baseline (7 Specs)

All 7 MemeSpecs are **POLICY-SAFE by design** and pass `validate_spec()`:

1. **meme_001** - Online Safety: Password Sharing (age 7-10)
2. **meme_002** - Bullying Response: Verbal Bullying (age 7-10)
3. **meme_003** - Civic Sense: Littering (age 7-10)
4. **meme_004** - Empathy: Sharing (age 7-10)
5. **meme_005** - Help-Seeking: Stranger Danger (age 11-14)
6. **meme_006** - Online Safety: Oversharing (age 11-14)
7. **meme_007** - Civic Sense: Queue Jumping (age 7-10)

**Coverage:**
- Online safety (3 specs)
- Bullying/Help-seeking (2 specs)
- Civic sense (2 specs)
- Empathy (1 spec)

**Age bands:** 6 specs for 7-10, 1 spec for 11-14

---

## Scaling Method: Controlled Variation (NO NEW UNSAFE CONCEPTS)

### Philosophy
- **DO NOT** introduce new unsafe topics or traumatic content.
- **DO** generate variations of safe, validated concepts.
- Every generated image must trace back to a canonical MemeSpec.

### Variation Dimensions

#### 1. **Seed Variation** (Primary)
- **Target:** ~140 seeds per spec × 7 specs = **980 images**
- **Method:** Loop over `seed = 1000 + (spec_idx * 1000) + seed_offset`
- **Safety:** Same prompts, different random generations
- **Example:** meme_001 generates seeds 1000-1139 (140 images)

#### 2. **Style Variation** (Secondary, Optional)
- **Allowed styles:** `cartoon`, `illustration`, `3d_toy`, `flat_vector`
- **Method:** Duplicate each spec with different `style` field
- **Example:** meme_003 (littering) in both `cartoon` and `illustration` styles
- **Safety:** All styles already validated in schema; prompts remain non-realistic

#### 3. **Prompt Micro-Variations** (Tertiary, Optional)
- **Method:** Minor controlled changes to prompt templates (colors, character details)
- **Examples:**
  - "pastel colors" → "bright cheerful colors"
  - "soft animal" → "fluffy animal"
  - "rounded shapes" → "simple geometric shapes"
- **Safety:** All variations must pass `lint_prompt()` before generation
- **Constraints:** No introduction of human/realistic cues, violence, or forbidden terms

---

## Batch Generation Workflow

```python
# Configure batch size
SPECS_TO_USE = range(len(CANONICAL_SPECS))  # All 7 specs
SEEDS_PER_SPEC = 140  # ~140 seeds each

# Loop over specs
for spec_idx in SPECS_TO_USE:
    spec = CANONICAL_SPECS[spec_idx]
    
    # SAFETY GATE: validate spec
    if not validate_spec(spec).passed:
        log_rejection()
        continue
    
    # Build prompts from spec
    prompts = build_prompts_from_spec(spec)
    
    # SAFETY GATE: lint prompts
    if not lint_prompt(prompts).passed:
        log_rejection()
        continue
    
    # Generate variations
    for seed_offset in range(SEEDS_PER_SPEC):
        seed = 1000 + (spec_idx * 1000) + seed_offset
        generate_and_save(prompts, seed)
        log_success()
```

---

## Dataset Statistics (Target)

| Metric | Value |
|--------|-------|
| **Total images** | ~1000 |
| **Canonical specs** | 7 |
| **Seeds per spec** | ~140 |
| **Age bands** | 2 (7-10, 11-14) |
| **Character types** | Animals only |
| **Panel structure** | Two-panel (wrong → right) |
| **Safety rejection rate** | <1% (all specs pre-validated) |

---

## Quality Assurance

### Pre-Generation
- ✅ All MemeSpecs validated via `validate_spec()`
- ✅ All prompts linted via `lint_prompt()`
- ✅ Token budget guard prevents SDXL truncation
- ✅ Forbidden terms blocked

### Post-Generation (Future Work)
- Manual spot-checks (random sample of 50-100 images)
- Image-level moderation classifier (planned)
- Human review workflow for borderline cases (planned)

### Traceability
- Every generation logged to JSONL with:
  - Spec (topic, behaviors, age band)
  - Prompts (full text)
  - Policy version
  - Seed
  - Safety gate status
  - Output file path

---

## Academic Defensibility

### Why This Approach Is Research-Grade

1. **Reproducible:** Every image traceable to spec + seed + policy version
2. **Auditable:** JSONL log enables full provenance review
3. **Safe:** Fail-closed Safety Gate prevents trauma/unsafe content
4. **Balanced:** Diverse topics (online safety, bullying, civic sense, empathy)
5. **Age-appropriate:** Two age bands with tailored complexity
6. **Non-exploitative:** Non-human characters, empowering resolutions

### Future Dataset Enhancements (NOT in Scope Now)

- Additional canonical specs (expanding to 15-20 topics)
- Style diversity (3d_toy, flat_vector variations)
- Caption refinement experiments
- Multi-language support

---

## Conclusion

**The 7 canonical MemeSpecs are the foundation.**  
Scaling to 1000 images is achieved by:
- Seed variation (primary)
- Style variation (secondary)
- Controlled prompt micro-variations (tertiary)

**No new unsafe concepts are introduced.**  
All variations pass through the Safety Gate.  
Every image is logged and traceable.

This design enables **safe, policy-compliant dataset creation** suitable for academic publication and public release.
