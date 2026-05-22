# Zendesk Ticket Resolver Skill

This skill allows the Gemini CLI to triage, analyze, and resolve Zendesk support tickets. It uses Playwright to navigate Zendesk and extract ticket information, bypassing complex SSO/2FA by maintaining a persistent Chrome profile.

## Features

- **Automated Triage**: Categorizes tickets by domain (Networking, K8s, IAM, etc.).
- **Severity Assessment**: Identifies the impact and urgency of issues.
- **Root Cause Analysis**: Leverages LLM capabilities to propose likely causes.
- **Automated Research**: Searches GCP/AWS documentation for resolution steps.
- **Response Generation**: Drafts empathetic and professional customer responses.

## Installation

### Prerequisites

- [uv](https://github.com/astral-sh/uv) installed on your system.
- Playwright browsers installed: `uv run playwright install chromium`

### Setup

1. Clone this repository to your Gemini skills directory (default: `~/.gemini/skills/`).
2. The skill is defined in `SKILL.md`.

## Usage

### 1. Initial Authentication

To use this skill, you first need to log in to Zendesk. Run the following command and log in via the browser window that opens:

```bash
uv run --with playwright python get_zendesk_tickets.py --login https://doitintl.zendesk.com/agent/tickets
```

Once logged in, close the browser window. The session will be saved in the `chrome_profile/` directory.

### 2. Resolving Tickets

You can ask the Gemini CLI to:
- "Check my Zendesk tickets"
- "Analyze ticket #123456"
- "Triage my queue"

Gemini will use the `get_zendesk_tickets.py` script to fetch data and then perform the analysis.

## Files

- `SKILL.md`: The skill definition for Gemini CLI.
- `get_zendesk_tickets.py`: Python script using Playwright for Zendesk scraping.
- `chrome_profile/`: (Excluded from git) Stores the persistent Chrome session.

## License

MIT
