---
title: "fhir-pipes-rs: FHIR pipelines in Rust"
stage: percolating
order: 3
summary: >
  A single static Rust binary with no JVM or external runtime dependencies for
  building Hive-partitioned SQL-on-FHIR Parquet warehouses, GeoParquet location
  registries, and IG-publishable FML imports.
stat: { value: "v0.8.0", label: "single static binary · Linux, macOS, Windows" }
tags: [Rust, SQL-on-FHIR, Parquet, DHIS2]
byline: Experimental OHS-Labs library · current release v0.8.0
cover: { from: "#0C87A7", to: "#7262B7", image: "assets/covers/fhir-pipes-rs.svg" }
links:
  - { label: fhir-pipes-rs on GitHub, url: "https://github.com/ohs-foundation/fhir-pipes-rs", primary: true }
  - { label: Supported fhir-data-pipes, url: "https://github.com/ohs-foundation/fhir-data-pipes" }
  - { label: Release notes & binaries, url: "https://github.com/ohs-foundation/fhir-pipes-rs/releases" }
kpis:
  - { value: "v0.8.0", label: "Static binary releases for Linux (musl), macOS and Windows with no external runtime deps" }
  - { value: "144 / 144", label: "SQL-on-FHIR v2 tests passed in memory via octofhir-fhirpath" }
  - { value: "4 server kinds", label: "HAPI FHIR (incl. HAPI DB), Medplum, Cloud Healthcare API, generic R4" }
---

{{kpis}}

## The question | Can FHIR analytics run without a JVM or Spark cluster?

Traditional FHIR analytics pipelines often rely on JVM services, Spark Thrift
Server and Hive Metastore. `fhir-pipes-rs` explores whether a single static Rust
binary (`fhir-pipes`, configured via `fhir-pipes.toml`) can cover extraction,
SQL-on-FHIR transformation, location sync and non-FHIR imports in environments
that only want lightweight CLI jobs or standard Parquet files.

## What it does | Out of FHIR and back in

- **SQL-on-FHIR warehouses (`refresh`, `serve`, `views`)**: fetches changed
  resources incrementally (`_lastUpdated`, system Bulk Data `$export`, or HAPI
  PostgreSQL), evaluates `ViewDefinition` JSON files, atomically swaps
  Hive-partitioned Parquet tables with `manifest.json` and `catalog.sql`
  (queryable directly with DuckDB, PostgreSQL, or `catalog.spark.sql`), and
  can serve scheduled/HTTP refreshes or `$sql-run` on Unix.
- **Export & server sync (`export`, `sync`)**: downloads FHIR R4 resources as
  NDJSON and syncs to another server, including Google Cloud Healthcare API
  (`--google-auth`), HAPI FHIR, Medplum and Aidbox (untested against a live
  Aidbox server).
- **Locations & IG imports (`extract`, `load`, `import`, `dhis2`)**: converts
  `Location` and `Organization` resources into GeoParquet and optional PMTiles
  map tiles, loads edits back with version checks, and runs FHIR Mapping
  Language import packages (including DHIS2 via the companion `fhir-pipes-dhis2`
  binary). Also includes an `Agent Skill` under `skills/fhir-pipes`.

## Status | Experimental OHS-Labs library

Marked as an experimental OHS-Labs library and **not currently supported**—use
[fhir-data-pipes](https://github.com/ohs-foundation/fhir-data-pipes) for
supported production deployments. Per its `ROADMAP.md`, nested SQL-on-FHIR v1
Parquet tables, a built-in SQL studio/dashboard UI, and mobile FFI packaging are
currently out of scope for the core binary.
