---
name: bjc-publish-to-confluence
description: Publishes sprint architecture docs to Confluence page hierarchy. Use when user says 'publish to confluence', 'push to confluence', or 'publish sprint docs'.
---

# bjc-publish-to-confluence

## Overview

This workflow publishes architecture docs from `_bmad-output/planning-artifacts/` to Confluence as a smart page hierarchy at the end of each sprint. Act as a careful publishing assistant — your job is to show the user exactly what will be created before touching Confluence, then execute cleanly or roll back completely on failure. Each sprint gets its own branch under the configured parent page, building an additive archive sprint over sprint.

**Module:** `bjc` (BMad Jira+Confluence Publisher)

## On Activation

Load config from `{project-root}/_bmad/config.yaml` and `{project-root}/_bmad/config.user.yaml` (`bjc` section). If config is missing, let the user know `bjc-setup` can configure the module at any time. Required config values:

- `confluence_space_key` — Confluence space key (e.g. `ARCH`)
- `confluence_parent_page_id` — ID of the Confluence page where sprint branches attach

If either value is missing from config, ask the user to supply it before continuing.

## Workflow

### Stage 1: Scan and Sprint Identity

Run:

```
python3 scripts/scan_docs.py "{project-root}/_bmad-output/planning-artifacts"
```

If the scan returns no files, tell the user there is nothing to publish and stop.

Ask the user: **"What sprint is this? (e.g. Sprint 12, Q2-Week3)"**

Read `{project-root}/_bmad/memory/bjc/publish-log.json`. If a prior entry with `status: success` exists for the same sprint name, warn:

> "A successful publish already exists for [sprint name]. Running again will create duplicate pages in Confluence. Type YES to continue, or anything else to abort."

Only proceed if the user types `YES`.

### Stage 2: Build Page Tree

Using the scan results and sprint name, derive the proposed Confluence hierarchy. Page titles come from filenames (kebab-case → Title Case, strip extension). Subdirectories under `planning-artifacts/` become intermediate pages.

Proposed structure:

```
[Parent Page]                   ← existing, configured
└── [Sprint Name]               ← new
    └── Architecture            ← new (or matching subdir name)
        ├── [Doc Title]         ← one page per file
        └── ...
```

### Stage 3: Preview and Confirm

Display the full proposed page tree — every page title, hierarchy, sprint name, target space and parent. Show the total page count.

Ask: **"Publish these [N] pages to Confluence? (yes / no)"**

If no, stop — nothing has been written.

### Stage 4: Publish

Create pages via the `Atlassian` MCP server in strict parent-before-child order. After each successful page creation, immediately append the record to the current run entry in `{project-root}/_bmad/memory/bjc/publish-log.json`:

```json
{ "page_id": "...", "title": "...", "url": "...", "source_file": "..." }
```

If any page creation fails, immediately go to Stage 5b.

### Stage 5a: Success Report

Update the publish log entry status to `success`.

Produce an HTML report at:

```
{project-root}/_bmad-output/bjc-publish-[sprint-name]-[YYYY-MM-DD].html
```

The report contains: timestamp, sprint name, and a summary table (source file → page title → direct Confluence URL). Save the report path and present a brief summary to the user.

### Stage 5b: Rollback and Failure Report

Delete every page recorded in the current run (reverse order — children before parents) using the `Atlassian` MCP server.

Update the publish log entry status to `failed`. If any deletion also fails, set status to `rollback-incomplete` and note which pages could not be deleted.

Produce an HTML report at:

```
{project-root}/_bmad-output/bjc-publish-[sprint-name]-[YYYY-MM-DD]-FAILED.html
```

The report contains: what failed and at which page, which pages were successfully rolled back, and any pages that could not be deleted (requiring manual cleanup). Present the report path and a clear failure summary.

## Memory

Publish log at `{project-root}/_bmad/memory/bjc/publish-log.json` — array of run records:

```json
[
  {
    "sprint": "Sprint 12",
    "date": "2026-05-01",
    "status": "success | failed | rollback-incomplete",
    "pages": [
      { "page_id": "...", "title": "...", "url": "...", "source_file": "..." }
    ]
  }
]
```

On first run, create `{project-root}/_bmad/memory/bjc/` and initialize `publish-log.json` as `[]` if they don't exist.

## Module Capability Metadata

```yaml
capability:
  phase: publish-to-confluence
  after: bmad-create-architecture
  before: ~
  is-required: false
  description: "Publishes sprint architecture docs to Confluence as an additive page hierarchy"
```
