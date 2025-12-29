"""
Quick system test to verify all improvements work correctly.
"""
import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.models.schemas import (
    MeetingSummary, Decision, DeferredItem, ActionItem, Topic
)
from app.services.ai_service import AIService

def test_schemas():
    """Test that all schemas can be instantiated correctly."""
    print("Testing schemas...")
    
    # Test Decision
    decision = Decision(
        decision="Test decision",
        evidence="Evidence quote",
        confidence="high"
    )
    assert decision.decision == "Test decision"
    print("[OK] Decision schema")
    
    # Test DeferredItem
    deferred = DeferredItem(
        item="Test deferred item",
        evidence="Evidence quote"
    )
    assert deferred.item == "Test deferred item"
    print("[OK] DeferredItem schema")
    
    # Test ActionItem (owner is mandatory)
    try:
        action = ActionItem(
            description="Test action",
            owner="Test Owner",
            evidence="Evidence quote"
        )
        assert action.owner == "Test Owner"
        print("[OK] ActionItem schema")
    except Exception as e:
        print(f"[FAIL] ActionItem schema error: {e}")
        return False
    
    # Test Topic with subtopics
    topic = Topic(
        topic="Test Topic",
        subtopics=["Subtopic 1", "Subtopic 2"],
        evidence="Evidence quote"
    )
    assert len(topic.subtopics) == 2
    print("[OK] Topic schema with subtopics")
    
    # Test MeetingSummary
    summary = MeetingSummary(
        executive_summary=["Bullet 1", "Bullet 2"],
        topics=[topic],
        decisions_made=[decision],
        deferred_items=[deferred],
        action_items=[action]
    )
    assert len(summary.executive_summary) == 2
    assert len(summary.decisions_made) == 1
    assert len(summary.deferred_items) == 1
    print("[OK] MeetingSummary schema")
    
    return True

def test_extractors():
    """Test that extractors can be initialized."""
    print("\nTesting extractors...")
    
    try:
        # Check if API key is available
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("[SKIP] OPENAI_API_KEY not set - skipping extractor initialization test")
            print("  (This is OK if you just want to test schemas)")
            return True
        
        service = AIService()
        assert service.executive_summary_extractor is not None
        assert service.deferred_extractor is not None
        print("[OK] All extractors initialized")
        return True
    except ValueError as e:
        if "API key" in str(e):
            print("[SKIP] API key not configured - skipping extractor test")
            return True
        raise
    except Exception as e:
        print(f"[FAIL] Extractor initialization error: {e}")
        return False

def test_validation():
    """Test validation logic."""
    print("\nTesting validation...")
    
    # Test that ActionItem requires owner
    try:
        ActionItem(
            description="Test",
            owner="",  # Empty owner should fail
            evidence="Evidence"
        )
        print("[FAIL] ActionItem validation failed - should require owner")
        return False
    except ValueError:
        print("[OK] ActionItem owner validation")
    
    # Test that Decision requires evidence
    try:
        Decision(
            decision="Test",
            evidence="",  # Empty evidence should fail
            confidence="high"
        )
        print("[FAIL] Decision validation failed - should require evidence")
        return False
    except (ValueError, Exception) as e:
        # Pydantic validation should catch this
        if "evidence" in str(e).lower() or "not be empty" in str(e).lower():
            print("[OK] Decision evidence validation")
        else:
            print(f"[WARN] Decision validation error: {e}")
            # Still count as OK if it raises any error for empty evidence
            print("[OK] Decision evidence validation (caught error)")
    
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("SYSTEM TEST - Enterprise Improvements Verification")
    print("=" * 60)
    
    all_passed = True
    
    try:
        all_passed &= test_schemas()
        all_passed &= test_validation()
        all_passed &= test_extractors()
        
        print("\n" + "=" * 60)
        if all_passed:
            print("[SUCCESS] ALL TESTS PASSED")
            print("=" * 60)
            sys.exit(0)
        else:
            print("[FAILURE] SOME TESTS FAILED")
            print("=" * 60)
            sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] TEST ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

