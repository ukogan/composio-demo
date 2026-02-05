# Composio Multi-App OAuth Demo

A Flask prototype demonstrating Composio's one-click OAuth for Gmail, Slack, and Google Drive, with query buttons that test the boundaries of read-only API permissions.

## Purpose

This demo explores the trade-offs between:
- **Traditional API setup**: Create OAuth apps in Google Cloud Console / Slack API, manage tokens yourself
- **Composio's approach**: Pre-registered OAuth apps, automatic token management, one-click authorization

## Quick Start

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env and add your COMPOSIO_API_KEY from https://composio.dev/settings

# 4. Run the app
python3 app.py
```

Open http://localhost:5001

## Features

### Connect Page
- One-click OAuth for Gmail, Slack, and Google Drive
- Connection status indicators
- Comparison table showing traditional vs Composio setup

### Gmail Queries (8 tests)
1. Count emails from boss
2. Boss email subjects
3. Full email content
4. Emails with attachments
5. List all labels
6. Unread count
7. Top senders analysis
8. Recent threads

### Slack Queries (6 tests)
1. List channels
2. List workspace users
3. Channel message history
4. DM history
5. Starred items
6. Find user by email

### Google Drive Queries (6 tests)
1. Recent files
2. Search by name
3. File comments
4. File permissions
5. Revision history
6. Recent changes

## Known Limitations

| Service | Limitation |
|---------|------------|
| Gmail | Attachment download may need separate action |
| Slack | No keyword search across all messages |
| Slack | Corporate workspaces may require admin approval |
| Drive | Reading file content needs export action |

## File Structure

```
composio-demo/
├── app.py                 # Flask backend with all routes
├── queries.py             # Query definitions for all services
├── templates/
│   ├── base.html          # Shared layout with nav
│   ├── connect.html       # OAuth connection page
│   ├── gmail.html         # Gmail queries
│   ├── slack.html         # Slack queries
│   └── drive.html         # Drive queries
├── static/
│   └── style.css          # Styles
├── requirements.txt
├── .env.example
└── README.md
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `COMPOSIO_API_KEY` | Your Composio API key from composio.dev/settings |
| `SECRET_KEY` | Flask session secret (auto-generated if not set) |

## Tech Stack

- **Backend**: Flask (Python)
- **Auth**: Composio SDK for OAuth
- **Frontend**: Vanilla HTML/CSS/JS with Jinja2 templates

## Resources

- [Composio Docs](https://docs.composio.dev/)
- [Gmail Toolkit](https://docs.composio.dev/toolkits/gmail)
- [Slack Toolkit](https://docs.composio.dev/toolkits/slack)
- [Google Drive Toolkit](https://docs.composio.dev/toolkits/googledrive)
