# Google Docs Adapter for Amos

Pulls Google Doc content into amos nodes via the `@gdoc:` reference scheme.

## Setup

1. Create OAuth credentials in [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Download the client JSON and save to `~/.config/amos/adapters/gdoc/credentials.json`
3. Install dependencies: `pip install google-auth google-auth-oauthlib google-api-python-client`
4. Run `python3 resolve.py auth` to login via browser

## Usage

In your amos node frontmatter:

```yaml
adapters:
  gdoc: "@github:tatolab/amos-adapters#gdoc"
```

In the node body:

```
@gdoc:1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms
```

The document ID is the long string in the Google Docs URL between `/d/` and `/edit`.

## Protocol

```
resolve.py auth          — Browser OAuth login, stores token
resolve.py auth-status   — Check authentication status
resolve.py resolve <id>  — Fetch doc title + body as JSON
resolve.py batch <json>  — Batch resolve multiple doc IDs
```
