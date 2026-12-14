# Approved master integration

The approved 24K vs 21K MP4 is a locked reference asset. It must not be edited, re-encoded, replaced, or silently used as a new creative export.

## Import into a local project checkout

Download the GitHub Actions artifact `dahbak-short-karat-24-vs-21` (artifact ID `16799025648`) from the workflow run recorded in [the asset manifest](./approved-video-manifest.md). Extract the original `karat-24-vs-21.mp4`, then run from the repository root:

```bash
SOURCE_MP4="/path/to/karat-24-vs-21.mp4" ./scripts/import-approved-master.sh
```

The script:
- verifies the exact SHA-256 and core media metadata;
- refuses mismatched input;
- imports to `assets/approved/karat-24-vs-21/`;
- never overwrites an existing different file;
- marks the imported MP4 and checksum file read-only.

The source artifact currently expires on 2026-12-21. Import it into durable storage before that date. The binary is intentionally not embedded in Git history.

## Production integration rules

1. Use this master as the baseline/reference cut.
2. Put all new 3D, Motion Canvas, typography, and transition work in separate draft outputs.
3. Do not alter approved narration, script, or master video.
4. Run timing/readability QA against the approved master and any proposed draft.
5. Only replace the master after explicit human approval of a separately identified candidate.
6. Publishing and scheduling remain out of scope without explicit approval.

## Current integration state

- [x] Approved asset and source provenance documented.
- [x] Hash-verified, non-destructive import script added.
- [x] Import script tested against the original MP4 (first import and idempotent second run).
- [ ] Binary imported into the durable project asset directory; requires running the script in a repository checkout with the downloaded artifact.
- [ ] Final mobile-device QA and separate release approval.
