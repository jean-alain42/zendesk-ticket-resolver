---
name: zendesk-ticket-resolver
description: Analyze and resolve Zendesk support tickets by categorizing them, identifying required skills, and proposing resolution steps using cloud provider documentation. Use this skill whenever the user mentions Zendesk tickets, support ticket triage, ticket resolution, customer support cases, or wants help investigating and resolving cloud infrastructure support requests — even if they just say "check my tickets" or "help with support queue".
author: Jean-Alain Mignon
---

# Zendesk Ticket Resolver

**Author:** Jean-Alain Mignon

A skill for triaging, analyzing, and resolving Zendesk support tickets using a local Playwright script for persistent authentication and native web search capabilities. It automates the end-to-end workflow of reading tickets from Zendesk, categorizing them by domain (Networking, Kubernetes, IAM, Billing, etc.), identifying the cloud provider and severity, researching solutions in GCP/AWS documentation, and producing a structured resolution proposal with root cause analysis, step-by-step fix instructions, relevant documentation links, and a draft customer response.

## Overview

This skill utilizes your built-in tools to:
1. Run a local Python script (`get_zendesk_tickets.py`) to bypass complex SSO/2FA by maintaining a persistent Chrome profile.
2. Analyze and categorize each ticket.
3. Use `search_web` and `read_url_content` to quickly find and extract relevant GCP/AWS documentation for resolution guidance.
4. Propose concrete next steps for resolution.

## Step 1: Access Zendesk Tickets

Use the `run_command` tool to execute `uv run --with playwright python ~/.gemini/skills/zendesk-ticket-resolver/get_zendesk_tickets.py <URL>` to navigate to the Zendesk agent dashboard and retrieve open tickets.

### Navigation

**Base URL**: `https://doitintl.zendesk.com/agent/tickets`

**Accessing a specific ticket**: Navigate directly by appending the ticket number to the base URL:
```
https://doitintl.zendesk.com/agent/tickets/{TICKET_NUMBER}
```
For example, ticket #297986 is at `https://doitintl.zendesk.com/agent/tickets/297986`.

This is the preferred approach — always navigate directly to the ticket URL rather than clicking through the list, as it's faster and more reliable.

**Listing tickets**: To see all open tickets, navigate to the base URL:
```
https://doitintl.zendesk.com/agent/tickets
```

**Authentication**: The python script handles authentication by detecting login redirects. If the script outputs an "Authentication required" error, you MUST stop and relay the exact `--login` command provided by the script to the user so they can log in interactively. Wait for them to confirm they have logged in before re-running the script.

### Reading Tickets

Once on a ticket page (or the ticket list):
1. To see the list of tickets, run `uv run --with playwright python ~/.gemini/skills/zendesk-ticket-resolver/get_zendesk_tickets.py https://doitintl.zendesk.com/agent/tickets`. Read the printed output to identify all visible open/pending tickets.
2. To read a specific ticket, run `uv run --with playwright python ~/.gemini/skills/zendesk-ticket-resolver/get_zendesk_tickets.py https://doitintl.zendesk.com/agent/tickets/{TICKET_NUMBER}`
3. Based on the output printed by the script, capture key information:
   - **Ticket ID** and subject line
   - **Requester** name and organization
   - **Priority** and status
   - **Full conversation thread** — read all messages from requester and any agent replies
   - **Tags** and any custom fields visible
   - **Attachments** — note any error logs, screenshots, or config files shared

## Step 2: Categorize the Ticket

Based on the ticket content, assign it to one or more categories:

| Category | Indicators |
|----------|-----------|
| **Billing & Cost** | Invoice questions, cost anomalies, budget alerts, commitment usage |
| **IAM & Access** | Permission errors, role assignments, service account issues, SSO |
| **Compute & Infrastructure** | VM issues, scaling problems, instance types, availability |
| **Networking** | VPC, firewall rules, DNS, load balancers, connectivity |
| **Storage & Database** | Disk issues, backup/restore, migration, replication |
| **Kubernetes & Containers** | GKE/EKS cluster issues, pod failures, deployments |
| **CI/CD & DevOps** | Pipeline failures, deployment issues, automation |
| **Security & Compliance** | Vulnerability alerts, audit findings, encryption |
| **Monitoring & Logging** | Alert configuration, log analysis, metrics |
| **Migration** | Cloud migration planning, data transfer, cutover |
| **Licensing & Quotas** | Service quotas, API limits, license management |

Also identify:
- **Cloud provider**: GCP, AWS, Azure, or multi-cloud
- **Severity assessment**: Critical (production down), High (degraded service), Medium (workaround exists), Low (informational)
- **Skills required**: What expertise areas are needed (e.g., "Kubernetes + Networking", "IAM + Security")

## Step 3: Research Resolution

Based on the category and cloud provider, look up relevant documentation using your `search_web` and `read_url_content` tools. Avoid using browser automation for this step as static web tools are much faster.

### For GCP issues:
Use `search_web` to query the Google Cloud documentation:
- Include `site:cloud.google.com/docs` in your search queries to restrict results.
- For known issues, you can search `site:cloud.google.com/support/docs/known-issues [service name]`.
- To find troubleshooting guides, search for `[service] troubleshooting site:cloud.google.com/docs`.

### For AWS issues:
Use `search_web` to query the AWS documentation:
- Include `site:docs.aws.amazon.com` or `site:repost.aws/knowledge-center` in your search queries.

### Research approach:
1. Identify the specific error messages or symptoms from the ticket.
2. Use `search_web` with targeted queries (e.g., `site:cloud.google.com/docs "error fetching metadata"`).
3. Identify the most promising documentation URLs from the search results.
4. Use `read_url_content` (or `read_browser_page` if necessary) to read the specific troubleshooting pages you found.
5. Look for similar issues and recommended fixes, noting any relevant CLI commands, API calls, or console steps that could help.

## Step 4: Propose Resolution

Present findings to the user in a structured format:

```
## Ticket Analysis: [Ticket ID] - [Subject]

### Category
- **Primary**: [category]
- **Secondary**: [category if applicable]
- **Cloud Provider**: GCP / AWS / Multi-cloud
- **Severity**: Critical / High / Medium / Low

### Skills Required
- [Skill 1]
- [Skill 2]

### Summary
[Brief description of the issue based on the ticket conversation]

### Root Cause Analysis
[What appears to be causing the issue, based on the symptoms described]

### Proposed Resolution Steps
1. [Step 1 — be specific, include commands or console paths where relevant]
2. [Step 2]
3. [Step 3]

### Relevant Documentation
- [Link 1 — title and why it's relevant]
- [Link 2]

### Suggested Response to Customer
[Draft a response the agent could send to the customer. The tone should be empathetic, professional, and action-oriented. Clearly acknowledge the impact of the issue, explain the root cause simply, and outline the exact next steps we are taking or that they need to take.]
```

## Workflow Options

The user can request different modes:

- **"Check my tickets"** or **"Show open tickets"** — List all open tickets with a brief summary and category for each
- **"Analyze ticket #[ID]"** — Deep dive into a specific ticket with full resolution proposal
- **"Triage my queue"** — Categorize and prioritize all open tickets, suggest which to handle first
- **"Help me resolve ticket #[ID]"** — Full analysis + documentation lookup + draft response

## Tips

- When multiple tickets share a common root cause, flag this pattern to the user
- If a ticket requires escalation (e.g., cloud provider support case), mention this in the resolution
- Always check for any previous internal notes or agent comments that might provide context
- If the ticket references specific resource IDs, project names, or account numbers, use these when searching documentation

## Example Output

```markdown
## Ticket Analysis: 297986 - GKE Pods Stuck in Pending

### Category
- **Primary**: Kubernetes & Containers
- **Cloud Provider**: GCP
- **Severity**: High

### Skills Required
- Kubernetes (GKE)
- Compute

### Summary
The customer reported that new pods deployed to their `prod-cluster-1` are stuck in the Pending state for the last 2 hours.

### Root Cause Analysis
Based on the provided error logs ("Insufficient memory"), the node pool has reached its maximum memory capacity, preventing the scheduler from assigning new pods.

### Proposed Resolution Steps
1. Navigate to the GKE clusters page in the GCP Console.
2. Select `prod-cluster-1` and go to the "Nodes" tab.
3. Edit the current node pool to either increase the machine type (e.g., from `e2-standard-4` to `e2-standard-8`) or increase the number of maximum nodes in the autoscaler.
4. Alternatively, use the following `gcloud` command to update the autoscaling limits:
   `gcloud container clusters update prod-cluster-1 --enable-autoscaling --min-nodes=1 --max-nodes=10 --zone=us-central1-a --node-pool=default-pool`

### Relevant Documentation
- [GKE Cluster Autoscaler Troubleshooting](https://cloud.google.com/kubernetes-engine/docs/troubleshooting/cluster-autoscaler) - Explains how to resolve pods stuck in pending due to lack of resources.

### Suggested Response to Customer
Hi there,

Thank you for reaching out! I understand that your new pods in `prod-cluster-1` are currently stuck in the Pending state, and I can see how this would be impacting your deployments.

Looking into the logs, this is caused by an "Insufficient memory" error. This means your current node pool has reached its maximum capacity and the cluster autoscaler cannot provision more resources to schedule the new pods.

To resolve this quickly, you can either:
1. Increase the maximum node count in your cluster autoscaler settings.
2. Upgrade the machine type of your nodes to one with more memory.

Please let me know if you'd like me to provide the exact `gcloud` commands to perform this update, or if you run into any issues applying these changes!

Best regards,
[Agent Name]
```
