# 2025 locked, exposure-blinded temporal validation

## Author-only key custody before tagging [R]

1. Install age yourself. On your own machine generate two independent age
   key pairs with age-keygen, one primary and one backup. Keep both private
   identities outside the repository and outside all directories accessible
   to assistants. Prefer separately protected external media or password
   manager storage. Never put private keys in Git, chat, logs, environment
   variables or command lines.
2. Put exactly two distinct public age1 recipients in
   `data/sealed/recipients.txt`, one per line, primary first. Use no comments
   or blank lines. Commit the public file before independent review and
   tagging. Do not put private identities alongside it.
3. Before using any 2025 data, encrypt a known synthetic string using
   `age -R data/sealed/recipients.txt`. Decrypt that same synthetic
   ciphertext twice, selecting only the primary identity on the first pass
   and only the backup on the second. Compare each result to the original
   string locally. If either fails, stop. Log only **both keys verified**
   after both comparisons succeed. Tool preflight cannot prove key custody.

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
rereads all three files before removing the original plaintext JSONL.
Record the outcome before committing the digest and manifest.

Use `python -B -m src.extract --verify-2025` for an authorized in-memory
comparison. This prints only MATCH or MISMATCH. Use a clean main checkout
with the tagged source and the digest and manifest present. Later commits
may add the seal records, provided the tag is an ancestor and all of
`src/` is identical to that tag. Verification needs neither legacy JSONL,
ciphertext nor private keys. The -B option disables bytecode writes.
