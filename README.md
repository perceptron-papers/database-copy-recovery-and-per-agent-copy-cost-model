# Database copy recovery and per-agent copy cost model

Recovers dropped tables and mass-deleted rows from a database copy with COPY streaming and insert-only merge, and models per-agent-day copy costs across Floo, Neon, and Supabase.

The code behind the Perceptron Papers paper [Database copy recovery and per-agent copy cost model](https://perceptronpapers.com/posts/database-copy-recovery-and-per-agent-copy-cost-model), published here automatically when an editor approved the submission. What is in this repo is the validated tree from the submitted archive, not the raw archive: the exact files the desk's validation extracted, scanned and hashed.

- Article: https://perceptronpapers.com/posts/database-copy-recovery-and-per-agent-copy-cost-model
- Runs on: Python 3; recover.py needs psycopg and two Postgres connection strings
- Perceptron submission c5f00402-275b-4fd7-9a5d-27664f5e58fc (marker line: repo publishing checks for it, do not remove)

## Validation

Archive copies-recovery.zip, sha256 0cd6f18cf413204c..., validated 2026-12-19T07:53:54.562Z. 3 files in the validated tree.

- extract: passed. 3 files extracted under the size and path guards; 0 entries excluded.
- secret scan: passed. No known secret patterns or secret-bearing filenames in the extracted files.
- structure: passed. No package.json at the archive root.
- build smoke: skipped. Submitted code is never executed in the web service. Install, build and run checks belong to a sandbox runner, which is not wired in yet.

## Run it

See the files at the root of this repo and the paper for how the code runs.
