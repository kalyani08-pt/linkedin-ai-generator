# Deployment and release checklist

## Recommended first release: local demo

Run from the repository root with an activated Python environment:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -v
python -m streamlit run app.py
```

Configure GEMINI_API_KEY and GEMINI_MODEL using a local ignored .env file or process environment variables. Do not put actual credentials in documentation, screenshots, source code, or exported evaluation reports.

## Before merging

- Revoke any previously exposed API keys and replace them locally.
- Verify `git ls-files -- .env` produces no output on the release branch and `git check-ignore -v .env` identifies the ignore rule.
- Audit all branches and historical commits for secrets and private database files. Ignoring a file or deleting it from the latest revision does not remove historical copies. Coordinate any history rewrite separately; do not force-push blindly.
- Back up the local SQLite database outside the repository before migration.
- Run the entire test suite and verify GitHub Actions on the final commit.
- Browser-test generation, analytics, refinement, alternatives, manual editing, semantic comparison, saving, search, filtering, favorites, export and confirmed deletion.
- Check error handling, narrow screen layout and keyboard navigation.
- Open a pull request to master and review before merging.

## Hosted deployment (not yet performed)

For a private single-user demo, use a Python-capable hosting environment with Streamlit, sufficient RAM/disk for CPU PyTorch and the embedding model, environment secrets, and a persistent writable directory for SQLite. The current database location is the application directory; use a persistent volume there or adapt the database path before hosting. Start with `python -m streamlit run app.py --server.address 0.0.0.0` and configure the platform's required port. Restrict access to the demo.

A public shared deployment requires additional engineering: authentication, tenant-specific data access, API quota/rate limits, abuse controls, backups, privacy disclosures and durable storage. Ephemeral hosting filesystems can lose SQLite data on restart. Do not share a live instance publicly until these issues are addressed.

No hosted deployment or production security audit is claimed.
