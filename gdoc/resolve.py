#!/usr/bin/env python3
"""
Amos adapter for Google Docs.

Usage:
  resolve.py auth          — Login via browser OAuth flow
  resolve.py auth-status   — Check if authenticated
  resolve.py resolve <id>  — Fetch document content by ID
  resolve.py batch <json>  — Batch resolve multiple document IDs

Reference format: document ID from the Google Docs URL
  e.g. @gdoc:1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms

Credentials stored in ~/.config/amos/adapters/gdoc/
"""

import json
import os
import sys
from pathlib import Path

CONFIG_DIR = Path.home() / ".config" / "amos" / "adapters" / "gdoc"
TOKEN_FILE = CONFIG_DIR / "token.json"
CREDENTIALS_FILE = CONFIG_DIR / "credentials.json"

# Google API scopes needed
SCOPES = ["https://www.googleapis.com/auth/documents.readonly"]


def get_credentials():
    """Load or refresh OAuth credentials."""
    try:
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
    except ImportError:
        print(
            "Missing google-auth library. Install with: pip install google-auth google-auth-oauthlib google-api-python-client",
            file=sys.stderr,
        )
        sys.exit(1)

    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json())

    return creds


def do_auth():
    """Run the browser-based OAuth flow."""
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        print(
            json.dumps(
                {
                    "error": "Missing google-auth-oauthlib. Install with: pip install google-auth google-auth-oauthlib google-api-python-client"
                }
            )
        )
        sys.exit(1)

    if not CREDENTIALS_FILE.exists():
        print(
            f"No OAuth client credentials found at {CREDENTIALS_FILE}",
            file=sys.stderr,
        )
        print(
            "Download your OAuth client JSON from Google Cloud Console and save it there.",
            file=sys.stderr,
        )
        sys.exit(1)

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
    creds = flow.run_local_server(port=0)
    TOKEN_FILE.write_text(creds.to_json())
    print("Authenticated successfully.", file=sys.stderr)


def do_auth_status():
    """Check if we have valid credentials."""
    creds = get_credentials()
    if creds and creds.valid:
        print(json.dumps({"authenticated": True}))
    else:
        print(json.dumps({"authenticated": False}))


def do_resolve(doc_id):
    """Fetch a Google Doc and return its content."""
    try:
        from googleapiclient.discovery import build
    except ImportError:
        print(
            json.dumps(
                {
                    "error": "Missing google-api-python-client. Install with: pip install google-api-python-client"
                }
            )
        )
        sys.exit(1)

    creds = get_credentials()
    if not creds or not creds.valid:
        print(json.dumps({"error": "Not authenticated. Run: <adapter> auth"}))
        sys.exit(1)

    service = build("docs", "v1", credentials=creds)
    doc = service.documents().get(documentId=doc_id).execute()

    title = doc.get("title", "")
    body_content = extract_text(doc)

    print(
        json.dumps(
            {
                "name": title,
                "description": title,
                "status": None,
                "body": body_content,
            }
        )
    )


def do_batch(refs_json):
    """Batch resolve multiple document IDs."""
    refs = json.loads(refs_json)
    results = {}
    for ref in refs:
        try:
            # Capture stdout from resolve
            import io
            from contextlib import redirect_stdout

            f = io.StringIO()
            with redirect_stdout(f):
                do_resolve(ref)
            results[ref] = json.loads(f.getvalue())
        except Exception as e:
            results[ref] = {"error": str(e)}

    print(json.dumps(results))


def extract_text(doc):
    """Extract plain text from a Google Doc JSON structure."""
    content = doc.get("body", {}).get("content", [])
    text_parts = []

    for element in content:
        if "paragraph" in element:
            paragraph = element["paragraph"]
            for elem in paragraph.get("elements", []):
                if "textRun" in elem:
                    text_parts.append(elem["textRun"]["content"])

    return "".join(text_parts).strip()


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <auth|auth-status|resolve|batch> [args]", file=sys.stderr)
        sys.exit(1)

    command = sys.argv[1]

    if command == "auth":
        do_auth()
    elif command == "auth-status":
        do_auth_status()
    elif command == "resolve" and len(sys.argv) >= 3:
        do_resolve(sys.argv[2])
    elif command == "batch" and len(sys.argv) >= 3:
        do_batch(sys.argv[2])
    else:
        print(f"Unknown command: {command}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
