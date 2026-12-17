# Baseline maintenance

Keep the supplied ZIP and synchronized references immutable. Work in an isolated copy. Never expose raw inputs, mounts, environment files or administration routes. Keep the public API read-only. No changes to unrelated services, HAProxy, DNS, firewall or certificates.

Use PYTHONNOUSERSITE=1 docker-compose on Labs. Limit changes to the baseline project. Never remove its volumes as an upgrade step. Back up before migrations. Verify the health URLs and compare existing service responses after a release.

Preserve the original benchmark, the seed and the information date of each market. Give every statistical change a version. Require temporal validation before promoting a new feature. Label simulations and missing data. Run verify.py inside the worker and npm run build plus node check.mjs in web. Browser tests default to the internal URL and require Edge.

Keep research inputs and the append-only database separate from public assets. Read BENCHMARK.md. Run bench/test_study.py, bench/audit.sql, bench/verify_export.py and web/test-study.mjs before research releases. Never silently replace an absent historical board.

## December 17, 2026 · Shooting & Scoring Efficiency

Keep EFF-1, EFF-2, WF-3 and SL-1 versioned separately. Keep raw research and cache files outside public assets. Run eff/verify.py, web/test-eff.mjs and the existing regression checks on research releases. Preserve historical cutoff dates when updating the current study snapshot.
