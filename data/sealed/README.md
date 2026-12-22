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
