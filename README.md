# QA Helper

Turn a Jira ticket and its linked GitHub PR into QA-ready `Test Notes`.

## Why Use This

- Saves QA from reading the full ticket, PR body, and diff manually.
- Produces crisp, actionable notes with exact expected values and regression areas.
- Updates only the Jira `Test Notes` section, leaving the rest of the ticket alone.
- Keeps terminal output quiet: one progress line, then the final notes.

## Command

Run:

```bash
ticket-testing-helper KAN-1
```

If the command is not on PATH, run it from this folder:

```bash
bin/ticket-testing-helper KAN-1
```

On Windows from this folder:

```cmd
bin\ticket-testing-helper KAN-1
```

## What It Does

- Reads the Jira ticket.
- Finds linked GitHub PRs.
- Reviews changed areas, expected behavior, validation cases, and regression risk.
- Adds or replaces the Jira `Test Notes` section.

## Defaults

Create a local `.ticket-testing-helper.env` file once:

```bash
JIRA_BASE_URL=https://example.atlassian.net
GITHUB_OWNER=octocat
GITHUB_REPOS=web,api
```

This file is ignored by Git, so personal workspace URLs and repo scopes are not pushed.
