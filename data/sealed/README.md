# Sealed 2025 extract

1. Extract 2025 Ek-1 with the frozen pipeline (tagged commit).
2. Encrypt it (e.g., `age` or `gpg -c`) to `kmo_2025.enc` and keep the key outside the repo.
3. Commit only `kmo_2025.sha256`, the SHA-256 of the plaintext CSV.
4. Do not decrypt or join it to 2025 weather until the OSF registration date is recorded in docs/DISCLOSURE.md.
