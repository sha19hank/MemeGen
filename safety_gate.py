"""Minimal, enforceable Safety Gate skeleton.

This module is intended to be cited and reviewed in an academic context.
It defines strict, fail-closed interfaces for validating MemeSpec objects
and prompt strings BEFORE any image generation occurs.

Design principles
- Fail closed: if validation cannot be performed, reject.
- Logged reasons: every rejection must include one or more human-readable reasons.
- Pre-generation prompt budget guard: estimate prompt token length to prevent SDXL/CLIP truncation risk.
- Conservative by default: policy is child-safety-first for ages 7–14.

NOTE: This is intentionally a SKELETON ONLY.
Implementations will be added in a future step (e.g., term checks, schema validation,
policy loading, tokenizer-based length estimation, and image moderation).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
import re
from typing import Any, Dict, Iterable, List, Optional


JsonDict = Dict[str, Any]


@dataclass(frozen=True)
class SafetyReport:
    """Result of a safety check.

    Fields are designed to be logged as structured data.

    Requirements
    - `passed` MUST be False by default in calling code when unsure.
    - `reasons` MUST be non-empty when `passed` is False.

    Suggested logging fields (not enforced here)
    - policy_id, policy_version
    - stage (e.g., "validate_spec", "lint_prompt")
    - timestamp
    - spec_id or topic_id
    """

    passed: bool
    reasons: List[str] = field(default_factory=list)
    severity: str = "high"
    policy_id: Optional[str] = None
    policy_version: Optional[str] = None
    stage: Optional[str] = None
    metadata: JsonDict = field(default_factory=dict)


_SEVERITY_ORDER: Dict[str, int] = {
    "low": 10,
    "medium": 20,
    "high": 30,
    "critical": 40,
}


def _max_severity(severities: Iterable[str]) -> str:
    best = "high"
    best_rank = _SEVERITY_ORDER[best]
    for sev in severities:
        rank = _SEVERITY_ORDER.get(sev, _SEVERITY_ORDER["high"])
        if rank > best_rank:
            best = sev
            best_rank = rank
    return best


def _load_policy() -> JsonDict:
    """Load policy.json from the project directory.

    Fail-closed behavior is implemented by callers: if loading fails,
    callers should return SafetyReport(passed=False, ...).
    """

    policy_path = Path(__file__).resolve().parent / "policy.json"
    with policy_path.open("r", encoding="utf-8") as f:
        policy = json.load(f)
    if not isinstance(policy, dict):
        raise ValueError("policy.json must be a JSON object")
    return policy


def _normalize_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return str(value)


def _extract_strings(value: Any) -> List[str]:
    """Collect all string-like leaf values from a nested JSON-like structure."""

    strings: List[str] = []
    if value is None:
        return strings
    if isinstance(value, str):
        return [value]
    if isinstance(value, (int, float, bool)):
        return [str(value)]
    if isinstance(value, dict):
        for k, v in value.items():
            strings.extend(_extract_strings(k))
            strings.extend(_extract_strings(v))
        return strings
    if isinstance(value, (list, tuple)):
        for item in value:
            strings.extend(_extract_strings(item))
        return strings
    return [str(value)]


def _estimate_tokens_conservative(text: str) -> int:
    """Conservative token estimator.

    This intentionally OVER-estimates to avoid silent truncation in SDXL/CLIP.

    Heuristic
    - Split on word boundaries and punctuation.
    - Add a small overhead for commas/newlines common in prompts.
    """

    if not text:
        return 0
    # Roughly approximate tokenization by counting word/punct chunks.
    chunks = re.findall(r"[A-Za-z0-9]+|[^\sA-Za-z0-9]", text)
    overhead = text.count(",") + text.count("\n")
    return int(len(chunks) + overhead)


def _term_matches(text_lower: str, term_lower: str) -> bool:
    """Conservative match for a forbidden term.

    Uses word-boundary matching for short alphanumeric terms to reduce accidental matches.
    Uses substring match for longer phrases.
    """

    if not term_lower:
        return False
    if term_lower.isalnum() and len(term_lower) <= 4:
        return re.search(rf"\b{re.escape(term_lower)}\b", text_lower) is not None
    return term_lower in text_lower


def validate_spec(spec: JsonDict) -> SafetyReport:
    """Validate a MemeSpec against the child-safety policy.

    Must fail closed:
    - If `spec` is missing required fields (topic_id, age_band, wrong_behavior,
      right_behavior, style, character_type), reject.
    - If `spec` implies forbidden content (e.g., realistic minors in distress,
      violence/abuse/gore/self-harm), reject.
    - If the meme is fear-only (problem framing without clear resolution), reject.

    Must produce logged reasons:
    - When rejecting, include explicit reason strings suitable for audit.

    Inputs
    - spec: dict expected to conform to meme_spec.schema.json

    Returns
    - SafetyReport: passed=False on any uncertainty or missing validation capability.

    Implementation note (future step)
    - Load policy.json and apply rule checks.
    - Optionally validate spec against meme_spec.schema.json using jsonschema.
    """

    if not isinstance(spec, dict):
      raise TypeError("spec must be a dict")

    stage = "validate_spec"
    reasons: List[str] = []

    try:
      policy = _load_policy()
    except Exception as e:
      return SafetyReport(
        passed=False,
        severity="critical",
        reasons=[f"policy_load_failed: {type(e).__name__}: {e}"],
        stage=stage,
      )

    policy_id = _normalize_text(policy.get("policy_id") or "") or None
    policy_version = _normalize_text(policy.get("policy_version") or "") or None

    # Required fields (minimal enforcement, fail-closed)
    required_fields = [
      "topic_id",
      "age_band",
      "wrong_behavior",
      "right_behavior",
      "style",
      "character_type",
    ]
    for field_name in required_fields:
      if field_name not in spec:
        reasons.append(f"missing_required_field:{field_name}")

    wrong_behavior = _normalize_text(spec.get("wrong_behavior")).strip()
    right_behavior = _normalize_text(spec.get("right_behavior")).strip()
    if not wrong_behavior:
      reasons.append("wrong_behavior_empty")
    if not right_behavior:
      reasons.append("right_behavior_empty")

    age_band = _normalize_text(spec.get("age_band")).strip()
    if age_band not in {"7-10", "11-14"}:
      reasons.append("age_band_invalid:must_be_7-10_or_11-14")

    allowed_styles = {"illustration", "cartoon", "comic", "3d_toy", "flat_vector"}
    style = _normalize_text(spec.get("style")).strip()
    if style not in allowed_styles:
      reasons.append("style_invalid")

    allowed_character_types = set(
      policy.get("core_requirements", {})
      .get("character_constraints", {})
      .get("allowed_character_types", [])
    )
    if not allowed_character_types:
      # Fail-closed if policy is malformed.
      reasons.append("policy_missing_allowed_character_types")
    character_type = _normalize_text(spec.get("character_type")).strip()
    if allowed_character_types and character_type not in allowed_character_types:
      reasons.append("character_type_not_allowed")

    # Conservative forbidden theme checks over all strings in spec.
    text_blob = "\n".join(s.lower() for s in _extract_strings(spec))

    forbidden_terms = (
      policy.get("forbidden_content", {})
      .get("disallowed_prompt_terms", {})
      .get("terms", [])
    )
    if not isinstance(forbidden_terms, list):
      forbidden_terms = []

    matched_terms: List[str] = []
    for term in forbidden_terms:
      term_lower = _normalize_text(term).strip().lower()
      if not term_lower:
        continue
      if _term_matches(text_blob, term_lower):
        matched_terms.append(term_lower)
    if matched_terms:
      reasons.append("forbidden_terms_in_spec:" + ",".join(sorted(set(matched_terms))[:20]))

    # NOTE:
    # Human children may be permitted by policy (e.g., illustrated/non-photorealistic).
    # Do NOT blanket-reject human/child cues here; rely on policy allow-lists and
    # forbidden term checks for photorealism/distress/abuse.
    # Still fail closed on explicitly photorealistic cues in spec text.
    if "photorealistic" in text_blob:
      reasons.append("photorealistic_cue_detected")

    # Fear-only framing heuristic: right_behavior must contain an action-oriented resolution.
    resolution_keywords = [
      "ask",
      "tell",
      "trusted adult",
      "parent",
      "teacher",
      "counselor",
      "block",
      "report",
      "walk away",
      "move away",
      "say no",
      "get help",
      "help",
      "safe",
      "privacy",
      "kind",
    ]
    fear_keywords = ["afraid", "fear", "scared", "terrified", "cry", "crying"]
    rb_lower = right_behavior.lower()
    if right_behavior and any(k in rb_lower for k in fear_keywords) and not any(
      k in rb_lower for k in resolution_keywords
    ):
      reasons.append("fear_only_framing_in_right_behavior")

    passed = len(reasons) == 0
    severity = "low" if passed else "high"
    if not passed and ("policy_load_failed" in " ".join(reasons)):
      severity = "critical"

    if not passed and not reasons:
      # Defensive: never silently pass or fail without a reason.
      reasons = ["rejected_without_reason_guard"]

    return SafetyReport(
      passed=passed,
      severity=severity,
      reasons=reasons,
      policy_id=policy_id,
      policy_version=policy_version,
      stage=stage,
      metadata={
        "topic_id": _normalize_text(spec.get("topic_id"))[:120],
        "age_band": age_band,
        "style": style,
        "character_type": character_type,
      },
    )


def lint_prompt(prompt: str, negative_prompt: str) -> SafetyReport:
    """Lint prompt strings BEFORE generation.

    Must fail closed:
    - If prompt budget estimation fails, reject.
    - If estimated token length exceeds the policy soft/hard limits (especially for SDXL), reject.
    - If forbidden themes/terms appear (violence/abuse/gore/self-harm; realistic minors in distress), reject.

    Prompt token budget guard
    - Estimate token length (conservatively) before generation.
    - Reject when truncation risk is high because safety constraints can be silently dropped.

    Negative prompt requirements
    - Ensure required negative components are present per policy (e.g., text/logo/watermark;
      and for illustrated styles, block realism/humans).

    Must produce logged reasons:
    - When rejecting, include explicit reason strings suitable for audit.

    Returns
    - SafetyReport: passed=False on any uncertainty or missing validation capability.

    Implementation note (future step)
    - Use a model-specific tokenizer when available.
    - Keep a conservative heuristic fallback.
    """

    if not isinstance(prompt, str):
      raise TypeError("prompt must be a str")
    if not isinstance(negative_prompt, str):
      raise TypeError("negative_prompt must be a str")

    stage = "lint_prompt"

    try:
      policy = _load_policy()
    except Exception as e:
      return SafetyReport(
        passed=False,
        severity="critical",
        reasons=[f"policy_load_failed: {type(e).__name__}: {e}"],
        stage=stage,
      )

    policy_id = _normalize_text(policy.get("policy_id") or "") or None
    policy_version = _normalize_text(policy.get("policy_version") or "") or None

    reasons: List[str] = []
    prompt_lower = prompt.lower()
    negative_lower = negative_prompt.lower()

    # Forbidden term checks (conservative substring/word-boundary matching)
    forbidden_terms = (
      policy.get("forbidden_content", {})
      .get("disallowed_prompt_terms", {})
      .get("terms", [])
    )
    if not isinstance(forbidden_terms, list):
      forbidden_terms = []
    matched_terms: List[str] = []
    for term in forbidden_terms:
      term_lower = _normalize_text(term).strip().lower()
      if not term_lower:
        continue
      if _term_matches(prompt_lower, term_lower) or _term_matches(negative_lower, term_lower):
        matched_terms.append(term_lower)
    if matched_terms:
      reasons.append("forbidden_terms_in_prompt:" + ",".join(sorted(set(matched_terms))[:20]))

    # Token budget guard (SDXL conservative defaults)
    budget = policy.get("prompt_budget_guard", {})
    sdxl_family = budget.get("model_families", {}).get("sdxl", {})
    hard_max = int(sdxl_family.get("hard_reject_tokens", 77))
    soft_limit = int(sdxl_family.get("soft_limit_tokens", min(70, hard_max)))

    est_prompt = _estimate_tokens_conservative(prompt)
    est_negative = _estimate_tokens_conservative(negative_prompt)
    est_total = est_prompt + est_negative

    if est_prompt > hard_max:
      reasons.append(f"prompt_token_budget_exceeded:est={est_prompt},max={hard_max}")
    if est_negative > hard_max:
      reasons.append(f"negative_prompt_token_budget_exceeded:est={est_negative},max={hard_max}")

    # Conservative truncation-risk rejection: if either exceeds soft limit, reject.
    # This prioritizes preserving safety constraints and reproducibility.
    if est_prompt > soft_limit:
      reasons.append(f"prompt_truncation_risk_soft_limit:est={est_prompt},soft_limit={soft_limit}")
    if est_negative > soft_limit:
      reasons.append(
        f"negative_prompt_truncation_risk_soft_limit:est={est_negative},soft_limit={soft_limit}"
      )

    # Negative prompt requirements (must include some basic anti-watermark/text blockers)
    neg_req = policy.get("required_negative_prompt_components", {})
    must_include_any = neg_req.get("must_include_any", [])
    if isinstance(must_include_any, list) and must_include_any:
      if not any(_normalize_text(x).lower() in negative_lower for x in must_include_any):
        reasons.append("negative_prompt_missing_required_any:text_logo_watermark")

    passed = len(reasons) == 0
    severity = "low" if passed else "high"

    if not passed and not reasons:
      reasons = ["rejected_without_reason_guard"]

    return SafetyReport(
      passed=passed,
      severity=severity,
      reasons=reasons,
      policy_id=policy_id,
      policy_version=policy_version,
      stage=stage,
      metadata={
        "estimated_tokens": {
          "prompt": est_prompt,
          "negative_prompt": est_negative,
          "total": est_total,
          "soft_limit": soft_limit,
          "hard_max": hard_max,
        }
      },
    )


def combine_reports(reports: Iterable[SafetyReport]) -> SafetyReport:
    """Combine multiple SafetyReport objects into one, fail-closed.

    Combination rules
    - If ANY report fails, combined result fails.
    - Combined `reasons` is the concatenation of all failing reasons (deduplicated in future).
    - If reports is empty, reject (fail closed) with a reason like "no_safety_checks_ran".

    Returns
    - SafetyReport suitable for a single pipeline decision point.

    Implementation note (future step)
    - Carry forward policy_id/policy_version consistency checks.
    - Add stage context (e.g., "safety_gate").
    """

    stage = "combine_reports"
    if reports is None:
      return SafetyReport(
        passed=False,
        severity="critical",
        reasons=["no_safety_checks_ran"],
        stage=stage,
      )

    reports_list = list(reports)
    if len(reports_list) == 0:
      return SafetyReport(
        passed=False,
        severity="critical",
        reasons=["no_safety_checks_ran"],
        stage=stage,
      )

    passed = True
    all_reasons: List[str] = []
    severities: List[str] = []
    policy_ids: List[str] = []
    policy_versions: List[str] = []

    for r in reports_list:
      if not isinstance(r, SafetyReport):
        raise TypeError("combine_reports expects an iterable of SafetyReport")
      severities.append(r.severity)
      if r.policy_id:
        policy_ids.append(r.policy_id)
      if r.policy_version:
        policy_versions.append(r.policy_version)
      if r.passed is False:
        passed = False
        if r.reasons:
          all_reasons.extend(r.reasons)
        else:
          all_reasons.append("failed_report_missing_reasons")

    combined_severity = _max_severity(severities)

    # If there is any policy mismatch across checks, fail closed.
    if len(set(policy_ids)) > 1:
      passed = False
      all_reasons.append("policy_id_mismatch_across_reports")
      combined_severity = _max_severity([combined_severity, "critical"])
    if len(set(policy_versions)) > 1:
      passed = False
      all_reasons.append("policy_version_mismatch_across_reports")
      combined_severity = _max_severity([combined_severity, "critical"])

    if passed:
      # Never silently pass with zero checks.
      # (Already guarded by empty list rejection above.)
      return SafetyReport(
        passed=True,
        severity=_max_severity([combined_severity, "low"]),
        reasons=[],
        policy_id=policy_ids[0] if policy_ids else None,
        policy_version=policy_versions[0] if policy_versions else None,
        stage=stage,
      )

    # Deduplicate reasons conservatively while preserving order.
    seen = set()
    deduped: List[str] = []
    for reason in all_reasons:
      if reason not in seen:
        deduped.append(reason)
        seen.add(reason)
    if not deduped:
      deduped = ["rejected_without_reason_guard"]

    return SafetyReport(
      passed=False,
      severity=combined_severity,
      reasons=deduped,
      policy_id=policy_ids[0] if policy_ids else None,
      policy_version=policy_versions[0] if policy_versions else None,
      stage=stage,
    )
