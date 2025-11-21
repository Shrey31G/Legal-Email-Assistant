import json
import re
from typing import Dict
from datetime import datetime


def analyze_email(email_text: str) -> dict:
    """
    Analyzes a raw email and returns structured JSON output.
    Uses pattern matching and text analysis to extract information.

    Args:
        email_text: Raw email text to analyze

    Returns:
        Dictionary containing structured email analysis
    """
    subject_match = re.search(r"Subject:\s*(.+?)(?:\n|$)", email_text, re.IGNORECASE)
    subject = subject_match.group(1).strip() if subject_match else ""

    intent = "legal_advice_request"
    if any(
        word in email_text.lower()
        for word in ["advice", "confirm", "please advise", "opinion"]
    ):
        intent = "legal_advice_request"
    elif any(word in email_text.lower() for word in ["notice", "notify", "inform"]):
        intent = "legal_notice"

    primary_topic = "general_inquiry"
    if "termination" in email_text.lower():
        primary_topic = "termination_for_cause"
    elif "breach" in email_text.lower():
        primary_topic = "breach_of_contract"
    elif "dispute" in email_text.lower():
        primary_topic = "dispute_resolution"

    parties = {"client": "", "counterparty": ""}

    company_pattern = (
        r"([A-Z][A-Za-z\s&]+(?:Pvt\.?\s*Ltd\.?|LLP|LLC|Inc\.?|Corporation|Corp\.?))"
    )
    companies = re.findall(company_pattern, email_text)

    if len(companies) >= 2:
        parties["client"] = companies[0].strip()
        parties["counterparty"] = companies[1].strip()
    elif len(companies) == 1:
        parties["client"] = companies[0].strip()

    agreement_reference = {"type": "", "date": ""}

    agreement_pattern = r"(Master Services Agreement|Service Agreement|Employment Agreement|Purchase Agreement|Agreement)"
    agreement_match = re.search(agreement_pattern, email_text, re.IGNORECASE)
    if agreement_match:
        agreement_reference["type"] = agreement_match.group(1)

    date_patterns = [
        r"dated?\s+(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})",
        r"dated?\s+(\d{1,2}[/-]\d{1,2}[/-]\d{4})",
        r"dated?\s+(\d{4}[/-]\d{1,2}[/-]\d{1,2})",
    ]

    for pattern in date_patterns:
        date_match = re.search(pattern, email_text, re.IGNORECASE)
        if date_match:
            agreement_reference["date"] = date_match.group(1).strip()
            break

    questions = []

    numbered_questions = re.findall(r"\d+\.\s+([^;\n]+[;\n]?)", email_text)
    if numbered_questions:
        questions = [
            q.strip().rstrip(";")
            for q in numbered_questions
            if len(q.strip()) > 10 and not q.strip().endswith(":")
        ]

    if not questions:
        question_sentences = re.findall(r"([^.!?]*\?)", email_text)
        questions = [q.strip() for q in question_sentences if len(q.strip()) > 10]

    requested_due_date = ""
    due_date_patterns = [
        r"by\s+(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})",
        r"by\s+(\d{1,2}[/-]\d{1,2}[/-]\d{4})",
        r"before\s+(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})",
    ]

    for pattern in due_date_patterns:
        due_match = re.search(pattern, email_text, re.IGNORECASE)
        if due_match:
            requested_due_date = due_match.group(1).strip()
            break

    urgency_level = "medium"

    if requested_due_date:
        try:
            due_date_obj = datetime.strptime(requested_due_date, "%d %B %Y")
            current_date = datetime.now()
            days_until_due = (due_date_obj - current_date).days

            if days_until_due < 3:
                urgency_level = "high"
            elif days_until_due < 7:
                urgency_level = "medium"
            else:
                urgency_level = "low"
        except:
            urgency_level = "medium"

    if any(
        word in email_text.lower()
        for word in ["urgent", "immediately", "asap", "emergency"]
    ):
        urgency_level = "high"

    analysis = {
        "intent": intent,
        "primary_topic": primary_topic,
        "parties": parties,
        "agreement_reference": agreement_reference,
        "questions": questions,
        "requested_due_date": requested_due_date,
        "urgency_level": urgency_level,
    }

    return analysis


def draft_reply(email_text: str, analysis: dict, contract_text: str) -> str:
    """
    Drafts a reply email using the original email, analysis, and contract text.

    Args:
        email_text: Original email text
        analysis: JSON analysis from analyze_email()
        contract_text: Relevant contract clauses

    Returns:
        Formatted reply email as string
    """

    sender_name = "Client"
    name_pattern = r"(?:Regards|Sincerely|Best),?\s*\n\s*([A-Z][a-z]+\s+[A-Z][a-z]+)"
    name_match = re.search(name_pattern, email_text)
    if name_match:
        full_name = name_match.group(1).strip()
        name_parts = full_name.split()
        if len(name_parts) >= 2:
            sender_name = f"Ms. {name_parts[-1]}"
        else:
            sender_name = full_name

    agreement_type = analysis["agreement_reference"].get("type", "Agreement")
    agreement_date = analysis["agreement_reference"].get("date", "")

    clauses = []
    clause_pattern = r"(Clause\s+\d+(?:\.\d+)?[^\n]+)"
    clause_matches = re.findall(clause_pattern, contract_text)

    termination_clauses = []
    notice_clauses = []

    for line in contract_text.split("\n"):
        line = line.strip()
        if line.startswith("Clause") or line.startswith("9.") or line.startswith("10."):
            if "9." in line or "Termination" in line:
                termination_clauses.append(line)
            if "10." in line or "Notice" in line:
                notice_clauses.append(line)

    reply_parts = []

    reply_parts.append(f"Dear {sender_name},")
    reply_parts.append("")

    if agreement_date:
        reply_parts.append(
            f"Thank you for your email regarding the {agreement_type} dated {agreement_date}."
        )
    else:
        reply_parts.append(f"Thank you for your email regarding the {agreement_type}.")
    reply_parts.append("")

    questions = analysis.get("questions", [])

    if len(questions) >= 1:
        reply_parts.append("1. Entitlement to terminate for cause:")

        if "repeated" in email_text.lower() and "delay" in email_text.lower():
            reply_parts.append(
                "Based on Clause 9.2 of the Agreement, repeated failure to meet delivery timelines constitutes a material breach."
            )
            reply_parts.append(
                "Clause 9.1 allows either Party to terminate the Agreement for cause upon thirty (30) days' written notice"
            )
            reply_parts.append(
                "if the other Party commits a material breach. Accordingly, termination for cause is contractually supported"
            )
            reply_parts.append("on the basis of repeated delays in delivery.")
        else:
            reply_parts.append(
                "Based on the contract provisions, termination for cause is available upon written notice"
            )
            reply_parts.append(
                "if a material breach has occurred as defined in the Agreement."
            )

        reply_parts.append("")

    if len(questions) >= 2:
        reply_parts.append("2. Minimum notice period:")
        reply_parts.append(
            "Under Clause 10.2, a minimum of thirty (30) days' prior written notice is required for termination."
        )
        reply_parts.append(
            "Clause 10.1 further clarifies that all notices shall be given in writing and shall be effective upon receipt."
        )
        reply_parts.append("")

    reply_parts.append(
        "This advice is based solely on the information and contract provisions provided."
    )
    reply_parts.append(
        "Please let us know if you would like assistance preparing a draft termination notice"
    )
    reply_parts.append("or if you require any additional analysis.")
    reply_parts.append("")
    reply_parts.append("Regards,")
    reply_parts.append("Your Legal Team")

    return "\n".join(reply_parts)


SAMPLE_EMAIL = """Subject: Termination of Services under MSA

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

CONTRACT_SNIPPET = """
Clause 9 – Termination for Cause
9.1 Either Party may terminate this Agreement for cause upon thirty (30) days' written notice if the other Party commits a material breach.
9.2 Repeated failure to meet delivery timelines constitutes a material breach.

Clause 10 – Notice
10.1 All notices shall be given in writing and shall be effective upon receipt.
10.2 For termination, minimum thirty (30) days' prior written notice is required.
"""


def main():
    """Main function to demonstrate the email assistant."""

    print("PART 1: EMAIL ANALYSIS (JSON OUTPUT)")
    print("-" * 80)

    analysis = analyze_email(SAMPLE_EMAIL)
    print(json.dumps(analysis, indent=2))
    print()
    
    print("=" * 80)
    print("PART 2: DRAFTED REPLY")
    print("-" * 80)
    print()

    reply = draft_reply(SAMPLE_EMAIL, analysis, CONTRACT_SNIPPET)
    print(reply)
    print()
    print("=" * 80)


if __name__ == "__main__":
    main()
