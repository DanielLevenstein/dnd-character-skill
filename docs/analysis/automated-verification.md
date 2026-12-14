# Release evidence and incident closure checks

[Four-branch comparison](README.md) · Checked 14 December 2026

## The tracked ZIP is identical on all four branches

**The distribution still delivers the original chat patch.** Every snapshot of `dist/create-dnd-character-sheets.zip` has SHA-256 `c999b67b8141efe8b5704603efe3c8eaccd05050335d35e9c948bbd38811c4b1`. The archive contains the shared chat versioning instructions but neither helper listed above. This finding applies to the ZIP tracked in Git. Separately deployed copies were not inspected.

Reproduce from the repository root with the four commits available locally.

```sh
for commit in 6a578a3 f09b22b 83b60d7 350f3f7
do
  git show "$commit:dist/create-dnd-character-sheets.zip" | shasum -a 256
done
unzip -Z1 dist/create-dnd-character-sheets.zip | grep -E 'SKILL.md|file_safety.py|editable_trackers.py'
```

## Checks before releasing v3

1. **Build and isolate.** Rebuild with [release_skill.py](../../release_skill.py). Record the source commit and new checksum. Extract the exact candidate ZIP outside the checkout. Compare the packaged skill instructions, references and scripts with that commit. Confirm both helpers load without access to the checkout.
2. **Protect originals.** In a fresh local folder and hosted chat, submit two different files with the same name. Confirm both stored originals match their input bytes. Simulate failed storage and verify processing stops.
3. **Exercise approval.** Approve A, reject B, edit A externally, then request C. Confirm C gets a fresh number, retains the player’s edits and excludes rejected changes. Verify the exact approved bytes and player filename. A failed external upload must leave the local accepted copy intact.
4. **Replay progression.** Follow the [Gaston test](../changes/changes-v3.md#run-the-handwritten-update-check). Confirm the level and HP increase once, trace each annotation and preserve the original layout. Test actual photo recognition separately. Markdown cannot verify OCR.
5. **Verify documents and fresh creation.** Reopen rendered Word and PDF files. Check layout, independent HP and coin edits, overflow and existing pages. Run a separate new-character session to check that maintenance questions do not interrupt creation.

If a check fails, hold the candidate, keep prior artifacts and player files intact, and record the failing environment, commit, ZIP checksum and reproduction steps. Repeat the affected checks after correction.

## Source tests passed on all four snapshots

Each run extracted only `.agents/` and `tests/` from the indicated Git commit into a fresh temporary directory. All ran with the same project Python environment and `python -m unittest discover -s tests`. The suites overlap and their test counts reflect different coverage.

| Branch | Commit | Source tests | File safety helper | Tracker helper |
|---|---|---:|---|---|
| v0 · original patch | [6a578a3](https://github.com/DanielLevenstein/dnd-character-skill/tree/6a578a31d8b025514a2172deddc55c8fa9f8501c) | 36 passed | Absent | Absent |
| v1 | [f09b22b](https://github.com/DanielLevenstein/dnd-character-skill/tree/f09b22bfc5dca91c965ae16797224d79a7f3d263) | 45 passed | Present | Absent |
| v2 | [83b60d7](https://github.com/DanielLevenstein/dnd-character-skill/tree/83b60d7a20a1f124567e4ba4d19103aa86189f02) | 39 passed | Absent | Present |
| v3 | [350f3f7](https://github.com/DanielLevenstein/dnd-character-skill/tree/350f3f7f65f8afaf38b84f5e291fe24ebca80f9e) | 56 passed | Present | Present |

V2 followed the original patch line and selectively addressed maintenance. V3 integrated selected v1 behavior on top of v2. The branch numbers alone do not establish which safeguards are present.
