import json
from email_assistant import analyze_email, draft_reply


def test_analyze_email_basic():
    """Test basic email analysis functionality"""
    print("Test 1: Basic Email Analysis")
    print("-" * 60)

    email = """Subject: Contract Review Request
    
Dear Counsel,
We refer to the Service Agreement dated 15 January 2024 between Tech Corp Pvt. Ltd. and Data Solutions LLP.

Please advise on the following:
1. Can we terminate this agreement early?
2. What are the penalty clauses?

We need your response by 25 November 2025.

Regards,
John Doe
Legal Head, Tech Corp Pvt. Ltd.
"""

    result = analyze_email(email)

    assert "intent" in result, "Missing 'intent' field"
    assert "primary_topic" in result, "Missing 'primary_topic' field"
    assert "parties" in result, "Missing 'parties' field"
    assert "questions" in result, "Missing 'questions' field"

    assert result["parties"]["client"] != "", "Client not extracted"
    assert len(result["questions"]) > 0, "Questions not extracted"

    print("✓ All structure checks passed")
    print("\nExtracted Data:")
    print(json.dumps(result, indent=2))
    print("\n")


def test_analyze_email_sample():
    """Test with the provided sample email"""
    print("Test 2: Sample Email from Assignment")
    print("-" * 60)

    sample_email = """Subject: Termination of Services under MSA

Dear Counsel,
We refer to the Master Services Agreement dated 10 March 2023 between Acme Technologies Pvt. Ltd. ("Acme") and Brightwave Solutions LLP ("Brightwave").

Due to ongoing performance issues and repeated delays in delivery, we are considering termination of the Agreement for cause with effect from 1 December 2025.

Please confirm:
1. Whether we are contractually entitled to terminate for cause on the basis of repeated delays in delivery;
2. The minimum notice period required.

We would appreciate your advice by 18 November 2025.

Regards,
Priya Sharma
Legal Manager, Acme Technologies Pvt. Ltd.
"""

    result = analyze_email(sample_email)

    assert (
        result["intent"] == "legal_advice_request"
    ), f"Intent mismatch: {result['intent']}"
    assert (
        result["primary_topic"] == "termination_for_cause"
    ), f"Topic mismatch: {result['primary_topic']}"
    assert (
        "Acme" in result["parties"]["client"]
    ), f"Client mismatch: {result['parties']['client']}"
    assert (
        "Brightwave" in result["parties"]["counterparty"]
    ), f"Counterparty mismatch: {result['parties']['counterparty']}"
    assert (
        result["agreement_reference"]["type"] == "Master Services Agreement"
    ), "Agreement type mismatch"
    assert (
        "10 March 2023" in result["agreement_reference"]["date"]
    ), "Agreement date mismatch"
    assert (
        len(result["questions"]) == 2
    ), f"Expected 2 questions, got {len(result['questions'])}"
    assert result["requested_due_date"] == "18 November 2025", "Due date mismatch"

    print("✓ All assertions passed")
    print("\nExtracted Data:")
    print(json.dumps(result, indent=2))
    print("\n")


def test_draft_reply_basic():
    """Test reply drafting functionality"""
    print("Test 3: Reply Drafting")
    print("-" * 60)

    email = """Subject: Termination Query

Dear Counsel,
We refer to the Agreement dated 1 June 2024 between Alpha Inc. and Beta LLC.

Please confirm:
1. Can we terminate?
2. What notice is required?

Regards,
Jane Smith
Alpha Inc.
"""

    contract = """
Clause 5 – Termination
5.1 Either party may terminate with 60 days notice.

Clause 6 – Notice
6.1 All notices must be in writing.
"""

    analysis = analyze_email(email)
    reply = draft_reply(email, analysis, contract)

    assert "Dear" in reply, "Missing greeting"
    assert "Regards" in reply or "Sincerely" in reply, "Missing closing"
    assert "Thank you" in reply, "Missing acknowledgment"
    assert len(reply) > 100, "Reply too short"

    print("✓ Reply generated successfully")
    print("\nGenerated Reply:")
    print(reply)
    print("\n")


def test_draft_reply_sample():
    """Test reply with sample data from assignment"""
    print("Test 4: Full Sample Email + Reply")
    print("-" * 60)

    sample_email = """Subject: Termination of Services under MSA

Dear Counsel,
We refer to the Master Services Agreement dated 10 March 2023 between Acme Technologies Pvt. Ltd. ("Acme") and Brightwave Solutions LLP ("Brightwave").

Due to ongoing performance issues and repeated delays in delivery, we are considering termination of the Agreement for cause with effect from 1 December 2025.

Please confirm:
1. Whether we are contractually entitled to terminate for cause on the basis of repeated delays in delivery;
2. The minimum notice period required.

We would appreciate your advice by 18 November 2025.

Regards,
Priya Sharma
Legal Manager, Acme Technologies Pvt. Ltd.
"""

    contract_snippet = """
Clause 9 – Termination for Cause
9.1 Either Party may terminate this Agreement for cause upon thirty (30) days' written notice if the other Party commits a material breach.
9.2 Repeated failure to meet delivery timelines constitutes a material breach.

Clause 10 – Notice
10.1 All notices shall be given in writing and shall be effective upon receipt.
10.2 For termination, minimum thirty (30) days' prior written notice is required.
"""

    analysis = analyze_email(sample_email)
    reply = draft_reply(sample_email, analysis, contract_snippet)

    assert "Ms. Sharma" in reply or "Sharma" in reply, "Recipient name not found"
    assert "10 March 2023" in reply, "Agreement date not referenced"
    assert (
        "Clause 9" in reply or "9.1" in reply or "9.2" in reply
    ), "Termination clause not cited"
    assert "Clause 10" in reply or "10.2" in reply, "Notice clause not cited"
    assert "30" in reply or "thirty" in reply, "Notice period not mentioned"
    assert "material breach" in reply, "Material breach not discussed"

    print("✓ All reply elements verified")
    print("\nFull Analysis JSON:")
    print(json.dumps(analysis, indent=2))
    print("\nGenerated Reply:")
    print(reply)
    print("\n")


def test_edge_cases():
    """Test edge cases and unusual inputs"""
    print("Test 5: Edge Cases")
    print("-" * 60)

    minimal_email = """Subject: Question
    
Please advise on contract termination.

Thanks,
User"""

    result = analyze_email(minimal_email)
    assert result is not None, "Failed on minimal email"
    print("✓ Minimal email handled")

    no_questions = """Subject: Information
    
This is just to inform you about the contract status.

Regards,
Manager"""

    result = analyze_email(no_questions)
    assert isinstance(result["questions"], list), "Questions should be a list"
    print("✓ No questions case handled")

    multiple_companies = """Subject: Multi-party Issue
    
We have an issue with ABC Corp. and XYZ Inc. regarding the agreement with DEF LLC.

Regards,
Legal Team, GHI Pvt. Ltd."""

    result = analyze_email(multiple_companies)
    assert result["parties"]["client"] != "", "Should extract at least one party"
    print("✓ Multiple parties handled")

    print("\n✓ All edge cases passed\n")


def run_all_tests():
    """Run all test functions"""
    print("=" * 60)
    print("LEGAL EMAIL ASSISTANT - TEST SUITE")
    print("=" * 60)
    print()

    tests = [
        test_analyze_email_basic,
        test_analyze_email_sample,
        test_draft_reply_basic,
        test_draft_reply_sample,
        test_edge_cases,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ Test failed: {e}\n")
            failed += 1
        except Exception as e:
            print(f"✗ Test error: {e}\n")
            failed += 1

    print("=" * 60)
    print(f"TEST RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
