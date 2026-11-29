# OHS Labs

Experiments building with OHS and applying AI that could become future Open Health
Stack (OHS) features or capabilities.

## The Labs website

The [`website/`](website/) folder holds the OHS Labs micro-site: one card per
experiment, with what we did, results, links and how to get involved. Netlify
builds it from this folder on every push to `main`. See
[website/README.md](website/README.md) to build it locally or change it.

## Add an experiment to the website

Each experiment on the site is one markdown file in
[`website/experiments/`](website/experiments/).

1.  Copy [`website/experiments/_template.md`](website/experiments/_template.md)
    to `website/experiments/<your-slug>.md`.
2.  Fill in the front matter (`title`, `stage`, `summary`, `links`, ...) and
    write the body: the question, what you did, results and takeaways.
3.  Run `python build.py --check` in `website/` to validate it, then open a
    pull request. Netlify posts a preview of the site on the PR.

If the experiment's code lives in this repo, put it in its own folder (like
[`fhir-slm-on-device/`](fhir-slm-on-device/)) and link that folder from the
markdown file.

### Stages

Every experiment has a `stage:` that sets its badge and filter on the site.
Move an experiment along by changing it in a pull request.

| Stage | Means |
|---|---|
| `proposal` | An idea we want to run. Looking for owners, data or a deployment. |
| `percolating` | Work in progress. A harness exists and early results are coming in. |
| `published` | Results, code and write-up are public, so anyone can rerun them. |
| `graduated` | It worked, and it now lives in an OHS project or pillar. |

## Experiments

| Experiment | Stage | Repo |
|---|---|---|
| Agentic coding evaluation on the OHS stack | Published | [labs-ohs-agent](https://github.com/ohs-foundation/labs-ohs-agent) |
| FHIR via small language models on device | Percolating | [fhir-slm-on-device](fhir-slm-on-device/) |
| OHS Agent Kit | Percolating | [ohs-agent-kit](https://github.com/ohs-foundation/ohs-agent-kit) |
| fhir-pipes-rs: FHIR pipelines in Rust | Percolating | [fhir-pipes-rs](https://github.com/ohs-foundation/fhir-pipes-rs) |

### Agentic coding evaluation on the OHS stack ([labs-ohs-agent](https://github.com/ohs-foundation/labs-ohs-agent))

Measures what it costs an AI coding agent to build a standards-based
health app compared with a custom one. The agent builds the same
antenatal care app from a blank project (No FHIR), with the OHS
libraries and a FHIR server (OHS), and with the same plus [agent
skills](https://github.com/ohs-foundation/labs-ohs-agent/tree/main/skills) for
the libraries (OHS + skills).

### FHIR via small language models on device ([fhir-slm-on-device](fhir-slm-on-device/))

Tests whether a small language model on a phone can read a patient's
FHIR record. It compares raw FHIR JSON with SQL-on-FHIR views and
Markdown (Tokempic) on tokens, speed and memory, with Gemma 4 E2B
running through LiteRT-LM.

### OHS Agent Kit ([ohs-agent-kit](https://github.com/ohs-foundation/ohs-agent-kit))

Packages OHS library skills, always-on invariants (`rules/AGENTS.md`), pinned
library versions (`versions.toml`), and planned verification hooks, FHIR MCP
tools (`wso2/fhir-mcp-server` and `ohs-build-mcp`), Python SDK (`ohs-agent-sdk`),
and CI eval gates across Antigravity, Claude Code, and Gemini CLI (Phase 0
pre-alpha, synthetic data only).

### fhir-pipes-rs: FHIR pipelines in Rust ([fhir-pipes-rs](https://github.com/ohs-foundation/fhir-pipes-rs))

Experimental OHS-Labs single static Rust binary (`v0.8.0`, no JVM or external
runtime dependencies) for pulling data out of and into FHIR R4 servers—building
Hive-partitioned SQL-on-FHIR Parquet warehouses (`refresh`, `serve`, `views`),
GeoParquet + PMTiles location registries, and IG-publishable FML imports
(`fhir-pipes-dhis2`). Not currently supported; use
[fhir-data-pipes](https://github.com/ohs-foundation/fhir-data-pipes) for
supported deployments.

## Proposals

These ideas are on the website as `proposal` cards. To pick one up, say so
on [Discord](https://discord.gg/sfgUU7AHZT) or open an issue.

- **Ask the FHIR warehouse in plain language.** Skills that pull context from
  the FHIR Implementation Guide, build queries and enforce read-only
  guardrails (e.g. no `DELETE`), with MCP for the database layer.
- **In-browser FHIR dashboards.** Concept for running SQL-on-FHIR queries and
  indicator dashboards directly in a browser tab over static Parquet tables and
  `catalog.sql` exported by `fhir-pipes-rs`, without Spark, Hive, or a BI backend
  server.
