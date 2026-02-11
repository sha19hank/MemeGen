"""Test script: Validate all canonical MemeSpecs through the Safety Gate."""

from meme_spec_library import CANONICAL_SPECS
import safety_gate

print("=" * 80)
print("CANONICAL MemeSpec VALIDATION TEST")
print("=" * 80)

passed = 0
failed = 0

for spec in CANONICAL_SPECS:
    report = safety_gate.validate_spec(spec)
    status = "✓" if report.passed else "✗"
    
    if report.passed:
        passed += 1
        print(f"{status} {spec['spec_id']}: {spec['topic_id']}")
    else:
        failed += 1
        print(f"{status} {spec['spec_id']}: {spec['topic_id']}")
        print(f"   Reasons: {report.reasons[:3]}")

print("\n" + "=" * 80)
print(f"SUMMARY: {passed} passed, {failed} failed")
print("=" * 80)

if failed == 0:
    print("✅ All canonical specs are POLICY-SAFE by design")
else:
    print(f"⚠️ {failed} specs need revision")
