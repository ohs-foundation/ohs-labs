---
title: In-browser FHIR dashboards
stage: proposal
order: 2
summary: >
  Concept for running SQL-on-FHIR queries and indicator dashboards directly in
  a browser tab over static Parquet tables and catalog.sql exported by
  fhir-pipes-rs—with no BI backend, Spark cluster, or Hive server.
stat: { value: "Proposal", label: client-side analytics over Parquet }
tags: [DuckDB, SQL-on-FHIR, Parquet, Dashboards]
byline: Concept · open to collaborators
cover: { from: "#7262B7", to: "#0C87A7", image: "assets/covers/in-browser-dashboards.svg" }
links:
  - { label: fhir-pipes-rs Parquet output, url: "https://github.com/ohs-foundation/fhir-pipes-rs", primary: true }
  - { label: Early studio PoC (exp/rust-fhir-pipes), url: "https://github.com/ohs-foundation/fhir-data-pipes/tree/exp/rust-fhir-pipes/experimental/fhir-pipes-rs/studio" }
  - { label: Suggest edits on GitHub, url: "https://github.com/ohs-foundation/ohs-labs/issues/new" }
---

## The idea | Point a browser tab at a Parquet warehouse

`fhir-pipes-rs` already writes flat SQL-on-FHIR `ViewDefinition` tables as
Hive-partitioned Apache Parquet alongside a DuckDB-ready `catalog.sql`, and
its `ROADMAP.md` keeps local SQL studios and dashboards out of the core Rust
binary (`No`). Instead of deploying Apache Superset, Spark Thrift Server and Hive
Metastore just to inspect population indicators, this proposal explores computing
cohort queries and cross-filtered charts directly in the browser over those
static Parquet exports.

## Starting points | Building on earlier Rust prototypes

- **Static warehouse outputs**: `fhir-pipes refresh` produces plain Parquet
  files and `catalog.sql` (`read_parquet(...)`), plus optional `rclone` push to
  object storage—eliminating always-on query middleware when data refreshes in
  batches.
- **Zero-Docker dashboard PoC**: an earlier proof of concept on
  `fhir-data-pipes` (`exp/rust-fhir-pipes`) prototyped a local Python DuckDB SQL
  studio (`duckdb_studio.py`) and interactive Synthea HIV/TB care-cascade views
  (`synthea_hiv_dashboard.html`) as a lightweight stand-in for Superset + Hive.
- **What we want to test**: move the query engine into the browser tab (for
  example via DuckDB-WASM over static Parquet or `catalog.duckdb`) using
  synthetic FHIR warehouses, and measure bundle load times, browser memory
  ceilings, and access-control patterns before touching real facility data.

## Status | Concept stage

Nothing is built or benchmarked in-browser yet. Looking for collaborators to
prototype a static viewer over synthetic `fhir-pipes-rs` Parquet exports and
`ViewDefinition` schemas.
