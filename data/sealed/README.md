# 2025 locked, exposure-blinded temporal validation

## Key custody before tagging • Author decision of 2026-12-22

The author permits assistants to install age, generate keys and run the
custody check. This permission does not extend to displaying or copying
private identities. Stage C still requires independent review and express
author approval.

1. Use two independent classic X25519 key pairs, primary and backup.
   For age v1.4.0 use `age-keygen -pq=false`. Keep private identities
   outside the repository, currently in `~/.kmo-age/`. Secret key lines
   must never be printed, logged, committed, put in chat, passed on a
   command line or stored in environment variables. Before the authorized
   run put `~/.local/bin` first on PATH with
   `export PATH="$HOME/.local/bin:$PATH"`. Check the executable hashes
   against [the setup log](../../docs/analysis_log.md).
2. Put exactly two distinct classic X25519 public age1 recipients in
   `data/sealed/recipients.txt`, one per line, primary first. Use no comments
   or blank lines. Commit the public file before independent review and
   tagging. Do not put private identities alongside it.
3. Before using any 2025 data, encrypt a known synthetic string using
   `age -R data/sealed/recipients.txt`. Decrypt that same synthetic
   ciphertext twice, selecting only the primary identity on the first pass
   and only the backup on the second. Compare each result to the original
   string locally. If either fails, stop. Log only **both keys verified**
   after both comparisons succeed. Tool preflight cannot prove key custody.

[R] Consider keeping a hash-verified backup of the source PDF. The author
may also choose to store a copy of the backup identity on separate media.

## Artifact boundaries [R]

Keep `kmo_2025.enc` local and ignored. The only seal outputs eligible for
commit are `kmo_2025.sha256` (the plaintext CSV digest) and
`kmo_2025.manifest`. Never stage incident rows. Do not decrypt or link to
weather before OSF registration is recorded in
[the disclosure](../../docs/DISCLOSURE.md) and the code release is tagged.

## Tag selection [R]

Stage C requires independent review of the exact commit containing all
Stage B changes and the public recipients file, followed by author approval.
Create the annotated tag `ek1-v1.0` on that commit. Seal from clean
`main` with exactly one matching annotated tag at HEAD. Lightweight tags
and other tag names do not qualify. Keep the entire tracked tree clean.
Never move or delete a tag. If any file under `src/` changes after tagging,
record the reason in the disclosure, repeat review and use a new annotated
tag such as `ek1-v1.1` for the next attempt.

## Stage C integrity procedure [R]

Use Python 3.10 with Unicode database 13.0.0, PyMuPDF 1.27.2.3 and
MuPDF 1.27.2. The seal checks these before input access. Verification
requires the same four versions in the manifest. The Python patch level,
operating system, release and architecture are diagnostic metadata only.

After the custody proof, review, approval and tag, use
`python -B -m src.extract --seal-2025` once. The preflight must succeed
before reading either 2025 input. Check the pinned PyMuPDF version, exact
input hashes, output absence and ignore policy. Compare the restored raw
cell count and require zero changes to previously retained cells. Review
only aggregate status counts and differences from 20 deaths and 173 injuries.
Do not adjust the records to match totals.

Check the manifest against the reviewed commit and tag, Python, PyMuPDF
and age versions, input and recipient hashes, 755 rows and the
[canonical CSV v1 specification](../../docs/codebook.md). The program
rereads all three files and calls fsync on each file and then on their
directory before removing the original plaintext JSONL. Check the absolute
age and Git paths and the SHA-256 of the age executable in the manifest.
Record the outcome before committing the digest and manifest.

Use `python -B -m src.extract --verify-2025` for an authorized in-memory
comparison. A fresh clone needs `git fetch --tags` before verification.
Success prints `MATCH`. Failure exits with code 1 and prints
`MISMATCH <reason>`, using a fixed check name without exception or
cell text. Check local tag availability on `git-error`, the runtime on
`environment` and the committed source on `source-diff`. Use a clean main checkout
with the tagged source and the digest and manifest present. Later commits
may add the seal records, provided the tag is an ancestor and all of
`src/` is identical to that tag. Verification needs neither legacy JSONL,
ciphertext nor private keys. The -B option disables bytecode writes.

## Failure recovery [R]

| Condition | Author action |
|---|---|
| A crash leaves an ignored `tmp*` directory in `data/sealed/` | The staging directory contains only ciphertext, digest or manifest copies. Log the incident and check the final artifacts. The author may then delete the leftover directory. |
| `artifact-sync` fails | Leave the legacy JSONL and all three outputs in place. Log the event and investigate storage durability before author-led recovery. |
| Failure before payload encryption | Expect no artifacts. Record the incident in DISCLOSURE, fix the cause, obtain review and use a new tag. |
| A 2025 cell fails validation | Stop. Only the author inspects the indicated page and row. Log the check and reference without copying cell text. Any rule change requires independent review and a new tag. |
| Crash after writing ciphertext or another partial output | A rerun refuses existing artifacts. Log the event and verify that the legacy file is intact. Only the author may delete the partial artifacts and retry from the same unchanged tag. |
| Readback or legacy removal fails after publication | Stop and preserve the files. Log the event. Check all three artifacts, verify the digest in memory and check the old file's hash before any author-only cleanup. |
| Key lost or wrong after sealing | Preserve the committed digest. Rebuild from the same tag, PDF hash and versions. Require MATCH with `--verify-2025`. After review and custody proof, use a separate author-controlled recovery procedure to re-encrypt those exact bytes to new recipients. Log the replacement. Never overwrite the commitment or repurpose the one-time seal command. |
| `--verify-2025` reports MISMATCH | Do not overwrite anything. Compare the environment versions, source hash and tag with the manifest. Report the discrepancy to the author. |
