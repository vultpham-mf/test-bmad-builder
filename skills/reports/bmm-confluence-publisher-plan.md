---
title: 'BJC — BMad Jira+Confluence Publisher Module Plan'
status: 'complete'
module_name: 'BMad Jira+Confluence Publisher'
module_code: 'bjc'
module_description: 'Publishes BMad Method architecture docs to Confluence as a smart page hierarchy at end of sprint'
architecture: 'single-workflow'
standalone: false
expands_module: 'bmm'
skills_planned:
  - bjc-publish-to-confluence
config_variables:
  - confluence_space_key
  - confluence_parent_page_id
created: '2026-04-30'
updated: '2026-04-30'
---

# BJC — BMad Jira+Confluence Publisher Module Plan

## Vision

At the end of each sprint, a BMad Method team has produced architecture docs — ADRs, solution design records, technical decisions — sitting in `_bmad-output/`. This module publishes those docs to Confluence as a smart page hierarchy: one sprint branch per run, permanently archived, never overwriting previous sprints. The team gets a living Confluence space that mirrors their project's architectural evolution without any manual page creation.

Target user: developers and architects using the BMad Method workflow who want their architecture artifacts visible to the wider team in Confluence.

## Architecture

**Decision: single workflow — `bjc-publish-to-confluence`**

This is a publishing action, not a conversational capability. There is no persistent persona, no accumulated memory between invocations, and no need for cross-session context. A workflow is the right fit: sequential phases with a clear start and end, interactive confirmation in the middle, and a deterministic outcome (published or rolled back).

An agent was considered and rejected — the interactive parts (asking sprint name, showing the preview tree, waiting for confirmation) are well within workflow capability. Adding an agent persona would add complexity without user value.

### Memory Architecture

**Minimal: single publish log per project.**

No curated memory or daily files needed. The only persistent state required is a publish log — a record of which Confluence pages were created in each run. This enables reliable rollback (know exactly which pages to delete on failure) and audit (see the history of what was published and when).

Log lives at: `{project-root}/_bmad/memory/bjc/publish-log.json`

### Memory Contract

| File | Purpose | Written by | Read by |
|------|---------|-----------|--------|
| `_bmad/memory/bjc/publish-log.json` | Records each publish run: sprint name, pages created (IDs + titles), timestamp, status (success/failed/rolled-back) | `bjc-publish-to-confluence` after each run | `bjc-publish-to-confluence` at start of run (to detect prior runs for same sprint name) and during rollback |

### Cross-Agent Patterns

Single workflow — no cross-agent coordination needed.

**bmad-help integration:** The module registers a contextual hint so that `bmad-help` surfaces "publish architecture docs to Confluence" as the suggested next step after sprint completion. This is a capability registration in the setup skill, not a runtime dependency — bmad-help reads registered hints from installed modules.

## Skills

### bjc-publish-to-confluence

**Type:** workflow

**Persona:** N/A — this is a workflow, not an agent.

**Core Outcome:** Architecture docs from `_bmad-output/` are published to Confluence as a correctly structured page hierarchy under the configured space and parent page, with the sprint name as the top-level branch. If anything fails, all pages created in that run are deleted and a failure report is produced.

**The Non-Negotiable:** Never leave Confluence in a partial state. Every run either completes fully or rolls back completely.

**Capabilities:**

| Capability | Outcome | Inputs | Outputs |
|------------|---------|--------|---------|
| Scan architecture docs | Discovers all `.md` files in `_bmad-output/planning-artifacts/`, skipping any file prefixed with `_` (draft convention), and builds the proposed page tree | `_bmad-output/planning-artifacts/` directory | In-memory tree: page names, hierarchy, source file paths |
| Preview & confirm | Shows the user the proposed Confluence page tree before any writes | Proposed tree, sprint name | Formatted tree display; user confirmation (proceed / abort) |
| Publish to Confluence | Creates all pages via Atlassian MCP in correct hierarchical order (parent before children) | Confirmed tree, sprint name, Confluence space key, parent page ID | Confluence pages created; publish log entry written |
| Rollback | Deletes all pages created in the current run if any step fails | Publish log entry for current run (page IDs) | All partial pages deleted; rollback report (HTML) |
| Success report | Summarises what was published as a scannable table: source file → Confluence page title → direct URL, with a timestamp header | Completed publish log entry | HTML report: timestamp, sprint name, summary table (file → page title → link) — shareable with stakeholders |
| Failure report | Explains what failed, what was rolled back, and what to try | Error details, rollback result, publish log entry | HTML report with failure cause, pages attempted, rollback confirmation |

> **Note:** Both the success and failure reports are good candidates for HTML output — they surface structured results the user will want to review, share, or reference.

**Memory:**
- Reads `_bmad/memory/bjc/publish-log.json` on activation to check for prior runs with the same sprint name (warn user if re-running for an existing sprint)
- Writes to `_bmad/memory/bjc/publish-log.json` after every run (success, failure, or rollback)

**Init Responsibility:** On first run, create `_bmad/memory/bjc/` directory and initialise `publish-log.json` as an empty array if it doesn't exist.

**Activation Modes:** Interactive only — requires user confirmation at the preview step before any writes occur.

**Tool Dependencies:**
- **Atlassian MCP server** — required for all Confluence operations (create page, delete page, get space info). Must be installed and authenticated before the workflow runs. The setup skill should verify connectivity and guide the user through authentication if needed.
  - Operations used: create page (with parent), delete page by ID, get page by ID (for rollback verification)
  - Pages are created in order: sprint parent page first, then child pages in document order

**Design Notes:**
- Page creation order matters — Confluence requires a parent page to exist before child pages can be attached. The workflow must create the sprint parent page first, then iterate children.
- Sprint name is collected at runtime (not from config) because it's a per-run value. The workflow asks: "What sprint is this? (e.g. Sprint 12, Q2-Week3)" — free text, used as the Confluence page title.
- Re-run detection: if the publish log contains a successful run for the same sprint name, soft-block — display a warning explaining duplicate pages will be created, and require the user to type `YES` to confirm before proceeding. Intentional friction, not a hard stop.
- File scan: `_bmad-output/planning-artifacts/`, all `.md` files, skip files prefixed with `_` (draft convention).
- Markdown → Confluence conversion: Atlassian MCP handles the storage format conversion. The workflow passes markdown content; the MCP layer handles rendering.

**Relationships:**
- Runs after `bmad-create-architecture` (bmm module) — architecture docs must exist in `_bmad-output/` before this workflow has anything to publish
- `bmad-help` surfaces this workflow as the next step after sprint close via the capability hint registered by the setup skill

---

## Configuration

| Variable | Prompt | Default | Result Template | User Setting |
|----------|--------|---------|----------------|--------------|
| `confluence_space_key` | "What is your Confluence space key? (e.g. ARCH, PROJ)" | none — required | `confluence_space_key = "{value}"` | false (project-level) |
| `confluence_parent_page_id` | "What is the ID of the parent page in Confluence where sprint pages should be created? (find it in the page URL)" | none — required | `confluence_parent_page_id = "{value}"` | false (project-level) |

Both are required — the workflow cannot run without them. Setup skill should validate that the MCP server can reach the configured space before completing setup.

## External Dependencies

| Dependency | Type | Required by | Setup handling |
|------------|------|-------------|----------------|
| Atlassian MCP server | MCP server | `bjc-publish-to-confluence` | Setup skill checks connectivity; if not authenticated, prompts user to run `mcp__claude_ai_Atlassian__authenticate`. Documents that the MCP server must be enabled in Claude Code settings. |

## UI and Visualization

No persistent UI or dashboard needed. The success and failure reports are HTML artifacts — produced per-run, saved to `_bmad-output/` alongside the architecture docs, and surfaced inline at the end of the workflow run.

## Setup Extensions

Beyond config collection, the setup skill should:

1. **Verify Atlassian MCP connectivity** — attempt a lightweight API call (e.g. get space info for the configured space key) to confirm the MCP server is authenticated and the space exists. Surface a clear error with remediation steps if it fails.
2. **Create memory directory** — scaffold `_bmad/memory/bjc/` and initialise `publish-log.json` as `[]` if it doesn't exist.
3. **Register bmad-help hint** — write the capability hint so bmad-help can surface this workflow at end of sprint.

## Integration

**As an expansion of `bmm`:** This module adds a post-sprint publishing step to the BMad Method workflow. It has no hard runtime dependency on bmm — it reads from `_bmad-output/` which any BMad project will have — but it only makes sense to install alongside bmm. The workflow is a natural capstone to the bmm sprint cycle.

**Independent value:** Even without bmm, the workflow can publish any markdown files placed in `_bmad-output/architecture/` to Confluence. The file → page mapping is path-based, not bmm-specific.

## Creative Use Cases

- **Cross-team visibility:** Publish at the end of every sprint and the Confluence space becomes a timestamped audit trail of every architecture decision made across the project lifetime — without any extra effort.
- **Onboarding tool:** New team members browse the Confluence archive to understand how the architecture evolved sprint by sprint, in the same order decisions were actually made.
- **Architecture review trigger:** The success report with direct Confluence links makes it easy to send "here's what changed this sprint" to stakeholders or reviewers immediately after publish.
- **Multi-project aggregation:** Teams running multiple projects with BJC end up with consistent, predictable Confluence structures across all projects — same hierarchy, same naming conventions, easy to cross-reference.

## Ideas Captured

- Core idea: at end of sprint, push architecture docs from `_bmad-output` to Jira Confluence pages
- Scope: architecture docs only (not all artifacts)
- Trigger: end of sprint — not mid-development
- Uses Jira/Confluence MCP server
- Expansion of BMad Method (bmm)
- Module code TBD → resolved to `bjc`
- Publisher style: Smart tree — Confluence page hierarchy mirrors doc structure (sprint → architecture → individual docs as child pages)
- Architecture docs = output from bmad-create-architecture (ADRs, solution design docs, markdown in _bmad-output/)
- Trigger: manual — user invokes explicitly at end of sprint
- bmad-help integration: bmad-help should surface "publish to Confluence" as the suggested next step after sprint completion
- Failure handling: rollback all pages published in that run, then generate a failure report
- Multi-sprint: Additive — each sprint gets its own new branch, old pages untouched. Confluence becomes a running archive.
- Sprint identification: ask user at runtime ("Sprint name or number?") — simple, explicit, no config dependency
- Preview step: always show proposed page tree before any MCP calls fire — user confirms before publish begins
- Rollback report references the preview tree to show exactly which pages succeeded vs. failed

## Build Roadmap

**Recommended order:**

1. **`bjc-publish-to-confluence`** (workflow) — the only skill in the module. Build it first and completely.
   - *Rationale:* There's only one skill. The setup skill is scaffolded by Create Module (CM) after this is built.

2. **Run Create Module (CM)** — scaffold the module infrastructure (setup skill, module registration) once the workflow skill is complete.

**Next steps:**

1. Build `bjc-publish-to-confluence` using **Build a Workflow (BW)** — share this plan document as context
2. When the workflow is built, return to **Create Module (CM)** to scaffold the module infrastructure
