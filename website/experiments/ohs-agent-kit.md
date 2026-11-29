---
title: OHS Agent Kit
stage: percolating
order: 2
summary: >
  Skills, rules, planned MCP tools and verification hooks that help AI coding
  agents build offline-first health apps with Open Health Stack
  libraries—packaging the domain layer across Antigravity, Claude Code and
  Gemini CLI.
stat: { value: "3 of 8", label: OHS library skills live in Phase 0 }
tags: [Agent Skills, Kotlin FHIR, MCP, Portable kit]
byline: Phase 0 (pre-alpha) · synthetic data only
cover: { from: "#7262B7", to: "#2FC2B5", image: "assets/covers/ohs-agent-kit.svg" }
links:
  - { label: ohs-agent-kit on GitHub, url: "https://github.com/ohs-foundation/ohs-agent-kit", primary: true }
  - { label: labs-ohs-agent benchmark, url: "https://github.com/ohs-foundation/labs-ohs-agent" }
  - { label: wso2/fhir-mcp-server, url: "https://github.com/wso2/fhir-mcp-server" }
kpis:
  - { value: "3 of 8", label: "OHS library skills live today (kotlin-fhir, kotlin-fhir-engine, kotlin-fhir-data-capture); 5 planned" }
  - { value: "3 harnesses", label: "Portable open assets for Antigravity, Claude Code and Gemini CLI" }
  - { value: "Phase 0", label: "Pre-alpha with rules/AGENTS.md and versions.toml; hooks, MCP and Python SDK planned toward v1.0" }
---

{{kpis}}

## Why | Domain knowledge for frontier coding agents

Agent harnesses already handle the model loop, context, tools and sandbox. What
they lack is up-to-date knowledge of Open Health Stack libraries—without it,
agents hand-roll FHIR JSON, invent codes and call outdated APIs.

In [labs-ohs-agent](https://github.com/ohs-foundation/labs-ohs-agent), five of
six models built a fully working offline FHIR app (10 out of 10 checks) with
OHS libraries plus Agent Skills, compared with 6 to 8 without them and at lower
token cost. `ohs-agent-kit` packages that domain layer (`model + harness +
ohs-agent-kit`) and adds deterministic verification checks before an agent says
it is done.

## What's inside | Phase 0 assets and planned stack

- **Available today (Phase 0, pre-alpha)**: three library playbooks under
  `skills/` (`kotlin-fhir` pinned to `1.0.0-beta05`, `kotlin-fhir-engine`
  `2.0.0-alpha02`, `kotlin-fhir-data-capture` `2.0.0-alpha02`), always-on
  invariants in `rules/AGENTS.md` (offline-first, KMP, `jvmTarget = 21`, synthetic
  data only), and `versions.toml` tracking current pins alongside Phase 1
  upgrade targets.
- **Planned skills (Phases 1 & 3)**: upgrade existing skills (`kotlin-fhir 1.0.0`,
  engine/SDC `2.0.0-alpha03+`, under 200 lines each) and add `kotlin-fhirpath`,
  `smart-guidelines-ig`, `ohs-player`, `fhir-info-gateway`, and `fhir-data-pipes`.
- **Planned harness & tooling (Phases 2–4)**: native plugin manifests for
  Antigravity, Claude Code and Gemini CLI; Gradle/FHIR stop-hooks and a PHI
  gate; `wso2/fhir-mcp-server` paired with `ohs-build-mcp` for offline IG
  validation, terminology and FHIRPath; a thin `ohs-agent-sdk` Python facade on
  `google-antigravity`; and required CI eval gates from `labs-ohs-agent`.

## Design rules | Portable and verified

1. **Portable first**: skills, rules, MCP servers and hook scripts follow open
   conventions; harness-specific files stay thin manifests.
2. **Deterministic over prompt**: schema, profile, terminology, compile and PHI
   checks belong in tools and hooks rather than skill prose.
3. **Synthetic data only**: no skill, hook, tool or sample touches real patient data.
4. **Releases drive skills**: OHS library updates trigger the eval suite; API
   claims are verified against library source rather than recalled from memory.

Proposed roadmap runs from Phase 0 (Dec 2026) through `v1.0` at WHA 2027 (Apr–May
2027); expect breaking changes while pre-alpha.
