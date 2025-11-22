# Legal Email Assistant

A simple Python tool that reads legal emails, extracts key details, and helps draft structured professional replies.

## Overview

This project processes legal emails to identify:

The parties involved

Agreement details

Key questions raised

Deadlines or due dates

Overall intent of the email

It then uses this information to generate a clear, well-formatted response.

## How to Run

**Run the demo:**
```bash
python email_assistant.py
```

**Run tests:**
```bash
python test_email_assistant.py
```


No external packages required — only Python standard library.

## Features

Extracts structured information from raw email text

Handles basic date formats and numbered questions

Generates reply drafts based on extracted data

Clean, modular functions (analyze_email and draft_reply)

## Structure
email_assistant.py
├── analyze_email()   # Processes incoming emails
├── draft_reply()     # Creates formal reply drafts
└── main()            # Sample demo

Notes

Designed as a simple prototype for legal email processing

Works best with formal business/legal communication

Fully implemented as per assignment requirements