---
name: ticket-testing-helper
description: Analyze a Jira ticket and its linked GitHub pull requests to help QA understand scope, risk, and testing needs. Use when the user provides a Jira issue key or asks for help preparing QA notes, test cases, regression areas, acceptance-criteria checks, or PR summaries tied to a ticket. Ask for missing Jira/GitHub configuration and keep the workflow read-only unless the user explicitly asks to update the Jira Test Notes section.
---

# Ticket Testing Helper

Help QA prepare for testing a Jira ticket by reading the ticket, finding related GitHub PRs, and summarizing the change in a test-focused way.

Use this skill as a portable workflow. Do not assume any company-specific Jira site, GitHub owner, project key, repository name, or workflow.

When invoked from this workspace's terminal launcher, the user has already provided a ticket id and may explicitly ask the agent to add or replace a `Test Notes` section on the ticket. In that mode, only edit the Jira ticket description section requested by the launcher; keep all other ticket content unchanged.

## Required Configuration

Ask for missing values before looking up ticket or PR details:

| Variable | Purpose | Example |
| --- | --- | --- |
| `JIRA_BASE_URL` | Jira site to read tickets from | `https://example.atlassian.net` |
| `JIRA_PROJECT_KEY` | Optional default project key | `ABC` |
| `GITHUB_OWNER` | GitHub user or organization to trust when scanning PR links | `octocat` |
| `GITHUB_REPOS` | Optional comma-separated repo allow-list | `web,api` |

The terminal command can read these values from `.ticket-testing-helper.env`, which is ignored by Git.

```bash
JIRA_BASE_URL=https://example.atlassian.net
GITHUB_OWNER=octocat
GITHUB_REPOS=web,api
```

## Terminal Command

Use the skill name plus the Jira ticket id:

```bash
ticket-testing-helper KAN-1
```

Default behavior:
- Reads `ticket-testing-helper/SKILL.md`.
- Uses `JIRA_BASE_URL` from the environment or ignored local config.
- Uses `GITHUB_OWNER` and `GITHUB_REPOS` when provided.
- Generates concise, actionable QA notes.
- Adds or replaces a `Test Notes` section in the Jira ticket description.
- Runs in fast mode with low reasoning and avoids broad GitHub searches.

## Tooling

Prefer configured MCP tools when available:
- Atlassian MCP: https://github.com/sooperset/mcp-atlassian
- GitHub MCP: https://github.com/github/github-mcp-server

If MCP tools are unavailable, ask whether the user wants to continue with browser-based lookup, REST APIs, pasted ticket/PR content, or a manual dry run.

## Workflow

Work through each step in order. Keep all actions read-only unless the user explicitly asked to update Jira `Test Notes`.

### Step 1 - Get Ticket And Scope

If not already provided, ask for:
- Jira ticket key, such as `ABC-123`
- `JIRA_BASE_URL`
- Repositories/services to include, or permission to infer them from linked PRs
- Desired output: PR summary, QA test plan, regression checklist, risk notes, or all of these

### Step 2 - Fetch The Jira Ticket

Fetch the Jira ticket from the configured Jira site with at least:

```json
["summary", "status", "description", "issuetype", "priority", "labels", "components", "fixVersions"]
```

Also fetch comments, attachments, acceptance criteria, and remote issue links when available and relevant.

### Step 3 - Identify Pull Requests

Scan the ticket description, comments, and remote links for GitHub PR URLs matching:

```text
https://github.com/<owner>/<repo>/pull/<number>
```

If `GITHUB_OWNER` is set, ignore PRs outside that owner unless the user explicitly approves them. If `GITHUB_REPOS` is set, skip repositories outside that allow-list and explain the skip.

Terminal fast path:
- Prefer explicit PR URLs from the ticket description, comments, or remote links.
- If no PR URL is found, do at most one scoped PR lookup inside the configured owner/repo allow-list.
- Do not run broad GitHub searches across all repositories.
- If no PR is found after the scoped lookup, produce Jira-only `Test Notes` and clearly say that no linked PR was found.

For each PR, summarize:
- owner/repo
- PR number
- title
- source branch
- target branch
- state
- files changed, grouped by area
- test files or QA notes mentioned in the PR
- check status when available

Only inspect PR comments, reviews, or review threads when the ticket or PR body explicitly says QA-relevant notes are there.

### Step 4 - Analyze Testing Impact

Use the ticket and PR details to identify:
- primary user flow changed
- acceptance criteria to verify
- impacted screens, APIs, jobs, feeds, or data models
- edge cases and negative cases
- regression areas
- dependencies, feature flags, migrations, config, or environment notes
- open questions or blockers

When code diffs are available, inspect changed files before writing the test plan. Prefer specific observations over generic QA advice.

### Step 5 - Produce QA Output

Match the output to the user's request.

Keep QA-facing notes crisp but complete:
- Prefer exact expected values over generic phrases.
- Use short bullets with one testable point per bullet.
- Include scope, main path, validation checks, success payload checks, regression areas, and evidence.
- Avoid vague advice such as "test checkout thoroughly" unless it is paired with concrete data or behavior.

For a concise PR/ticket summary, include:
- ticket title and current status
- linked PRs
- what changed
- risk level with reason
- what QA should focus on first

For a test plan, include:
- scope
- assumptions
- test data needed
- test cases with clear expected results
- regression checklist
- out-of-scope areas
- open questions

For a regression checklist, include:
- grouped checklist items by product area
- highest-risk checks first
- any environment or data setup notes

For a Jira `Test Notes` section, use this compact structure:
- Scope: what changed and what is explicitly out of scope.
- Main path: exact product/data inputs and expected summary values.
- Validation checks: concrete blocked states and expected errors.
- Success check: expected payload or confirmation fields.
- Regression focus: highest-risk nearby behaviors.
- Evidence: PR tests/checks, noting gaps when checks are missing.

## Guardrails

- Stay read-only unless the user explicitly asked to update Jira `Test Notes`.
- Do not modify PRs or repository state.
- Do not create, edit, transition, or comment on Jira tickets unless the user explicitly asks in a separate request and an appropriate writing workflow is available.
- If a terminal launcher prompt explicitly asks to update `Test Notes`, that counts as the separate write request. Update only that section in the description.
- Do not expose secrets or private tokens.
