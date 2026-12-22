# Analysis log

One entry per run. Columns: date, script, git commit, data, purpose, status.
"Exploratory" runs never replace the pre-specified primary analysis.

| Date | Script | Commit | Data | Purpose | Status |
|---|---|---|---|---|---|
| 2026-12-18 | `prototype/make_one_dataset.py` + `check_equivalence.py` | untracked | synthetic (world seed 0, sim seed 1, true RR 1.10) | Re-create the model-equivalence dataset; confirm pyfixest coefficient and SEs match protocol E.4.1, and add a package-free conditional-likelihood check. R side (`equiv.R`) not re-run: R not installed in this environment | exploratory, synthetic |
| 2026-12-18 | `prototype/summarize.py` on stored `results/sims*.jsonl` | untracked | synthetic Monte Carlo output (not re-simulated) | Re-summarise stored output; every row of protocol E.4.2 matches | exploratory, synthetic |

No run so far touches real incident data joined to real weather.

## 2026-12-20 • Ek-1 extraction

[P] Input keys below identify the local KMO annual reports by SHA-256. Each year
in the run table refers to its digest here. “Six” means 2018–2022 and 2025.
The inline probes ran under Python 3.10.14 with PyMuPDF 1.27.2.3. All runs in
this section are exploratory engineering checks. No model was fitted.

| Year | SHA-256 of `data/raw/kmoYYYY.pdf` |
|---|---|
| 2018 | `ea40ae980c6db1346d231669c62c070fed395d9b1ba894ff2a11466aa3e74d67` |
| 2019 | `390b78017ccde23b000230eb3599afa2000dc60964fc7441a92a666ad67fe003` |
| 2020 | `aeb54bc6450f50a8089d6f9595228a7ea99839da534e321cac9af56f1e786d71` |
| 2021 | `bdceef1bf9525d9155454e11809c60f9a2cf0a64a5adbcf6547f11c66c60bb80` |
| 2022 | `bad696e169ae70377e68c6671c7fb0ff8c6e780ab927e523751f231f9b0a9a25` |
| 2025 | `bb9e36d192fe6e56fa6d33419af43f6c7b0840a74caee7d42956454bb7d59a6d` |

| Date | Script | Base commit | Input keys | Purpose and outcome [P] | Status |
|---|---|---|---|---|---|
| 2026-12-20 | `shasum -a 256` | 65bab21 | Six | Fingerprint the input PDFs | exploratory |
| 2026-12-20 | inline Python 01 | 65bab21 | Six | Locate appendix boundaries using Ek-1 searches and drawing counts | exploratory |
| 2026-12-20 | inline Python 02 | 65bab21 | Six | Sample grid dimensions, header text and keyword hit counts at candidate boundaries | exploratory |
| 2026-12-20 | inline Python 03 | 65bab21 | Six | Count grids and rows, compare headers and widths. Check date shapes and type labels for 2018–2022 only | exploratory |
| 2026-12-20 | inline Python 04 | 65bab21 | 2020, 2021 | Inspect missing cell geometry on candidate pages 29 and 31 respectively. Only the latter had an extra band | exploratory |
| 2026-12-20 | inline Python 05 | 65bab21 | 2020, 2021 | Check bottom bands on pages 30 and 31 respectively using word positions and type-column counts | exploratory |
| 2026-12-20 | inline Python 06 | 65bab21 | 2020–2022, 2025 | Confirm headers. Test excluding a crossing rule on the two affected pages | exploratory |
| 2026-12-20 | inline Python 07 | 65bab21 | 2018–2022 | Check date validity, report year, count-only casualty formats and missing or replacement characters | exploratory |
| 2026-12-20 | inline Python 08 | 65bab21 | 2025 | Render only the page 15 header in memory to check the blank eighth heading and spelling of column 13 | exploratory |
| 2026-12-20 | inline Python 09 calling `src.extract.layout.page_rows` | 65bab21 + working tree | Six | Check header signatures, cell presence and independent event-column word counts on every page | exploratory |
| 2026-12-20 | inline Python 10 | 65bab21 | 2025 | Diagnose probe 09, which stopped at the second body row on each 2025 page. Check the empty, vertically merged gutter on pages 15, 16 and 36 | exploratory |
| 2026-12-20 | `python -m src.extract` | 65bab21 + working tree E1 | Six | Extract local JSONL, verify event-column counts, page coverage, provenance uniqueness and lossless serialization. All six totals matched | exploratory |
| 2026-12-20 | `python -m unittest discover -s tests -v` | 65bab21 + working tree E1 | Synthetic fixtures T1 | Six tests passed, including privacy, date precision, year restrictions and grid guards | exploratory |
| 2026-12-20 | `wc -l` | 65bab21 + working tree E1 | Outputs O1 | Recount saved lines by year | exploratory |
| 2026-12-20 | inline Python 11 | 65bab21 + working tree E1 | Six and outputs O1 | Reopen JSONL and check counts, page sets, consecutive indices, method and input digest. For 2018–2022 also check date and type flags, withheld fields and ASCII encoding | exploratory |

[P] E1 is SHA-256 `a25cb8536969217d4b16f0ba8bcd33b0c2eee74edc9f42f6dcc3cece2ddd58f4`
of the concatenated extractor Python files in order `__init__.py`, `__main__.py`,
`layout.py`, `normalize.py`. T1 is SHA-256
`0583542194c89fcea28be69d1ec0d005ce7502c5f8397615e51d8b6e9ade3ee0`
of `tests/test_extract.py`, including its inline synthetic data.

[P] O1 identifies the six private outputs from E1.

| Year | SHA-256 of `data/processed/ek1_YYYY.jsonl` |
|---|---|
| 2018 | `6eb85c6061de624bd197126511c6ba929c349c55bc21db7af5343b7f67878cf4` |
| 2019 | `27059ea5b8995cc347319786ca89dd23efef42d629876793f7142ba9bbdf918e` |
| 2020 | `fea55001a754231acfed7c6d2d0b146f2e85cea43102f73de436d519ef73491c` |
| 2021 | `e7690b79da8d2f30a6d9c88e1a473a4ea3a61d8b9d424fc4d0d6becf4078079a` |
| 2022 | `561b3bbee4a2877256b5403b1b04cd28e1b2bdc81c4864443e634c8db51ab866` |
| 2025 | `30838ae7dfdf29088679ebee37df46de2fe07550f3d6ae365ba621dc60802c17` |

## Independent review on 2026-12-20, recorded 2026-12-21

[U] Reviewer-supplied history. The base revision and input keys refer to the
E1 working tree and the six PDF and O1 hashes listed above. The reviewer did
not supply separate script, scratch-copy or environment hashes. No rerun of
the review on 2025 was made to fill those gaps.

| Date | Script or operation | Base | Input keys | Purpose and scope | Status |
|---|---|---|---|---|---|
| 2026-12-20 | Reviewer, in-memory re-extraction | 65bab21 + E1 | Six and O1 | Byte comparison with saved JSONL | exploratory, read-only |
| 2026-12-20 | Reviewer, pdfplumber | 65bab21 + E1 | Six | Compare 37,866 table cells with PyMuPDF, zero differences reported | exploratory, read-only |
| 2026-12-20 | Reviewer, mutation tests | 65bab21 + E1 | Scratch copy of E1 and T1 | Nine of twelve deliberate faults reportedly survived | exploratory, synthetic |
| 2026-12-20 | Reviewer, aggregate diagnostics | 65bab21 + E1 | Six and O1 | 2025 restricted to counts of cell mismatches, event types, withheld cells, casualty totals, whitelisted word frequencies in withheld casualty cells and line-break hyphens. No individual rows, dates, locations or names displayed | exploratory, read-only |

## 2026-12-21 • Local extraction revision

[P] Five denotes the 2018–2022 PDF hashes above. O1-five denotes the
corresponding E1 JSONL hashes. All checks below are exploratory engineering
checks. No real 2025 extract was read or generated in this revision.

| Date | Script | Base | Input keys | Purpose and outcome | Status |
|---|---|---|---|---|---|
| 2026-12-21 | `shasum -a 256` | 65bab21 + E1 | Five, O1-five and T1 | Verify baselines before editing | exploratory |
| 2026-12-21 | inline Python 12 | 65bab21 + E1 | Five | Check annual text totals with restricted numeric phrases on pages before Ek-1 | exploratory |
| 2026-12-21 | inline Python 13 | 65bab21 + E1 | O1-five | Count location wrap patterns and previously suppressed fields without displaying values | exploratory |
| 2026-12-21 | inline Python 14 | 65bab21 + draft `2a11257326751884a73bc46dd4127e4ead369e140af4b7af086b8b536d2be288` | Five and O1-five | In-memory validation, text comparisons, province-token checks, cell changes and the two 2020 source checks | exploratory |
| 2026-12-21 | `python -m unittest discover -s tests -v` | 65bab21 + E2 | T2a | All 15 synthetic tests passed, including PDF geometry and mock sealing | exploratory, synthetic |
| 2026-12-21 | `python -m src.extract --diff` | 65bab21 + E2 | Five and O1-five | Validate five years before replacement. Save O2 and the private field-level difference file D2 | exploratory |
| 2026-12-21 | inline Python 15, mutation harness | 65bab21 + E2 | T2a | Scratch baseline passed. Of 16 separate faults, bypassing the count check alone went undetected | exploratory, synthetic |
| 2026-12-21 | inline Python 16 | 65bab21 + E2 | O2 and D2 | Check saved fields, modes and hashes. Reverse all changes in memory and verify all five original O1 hashes | exploratory |
| 2026-12-21 | `python -m unittest discover -s tests` | 65bab21 + E2 | T2b | Add excess rows with valid consecutive indices to isolate the count check. All 15 tests passed | exploratory, synthetic |
| 2026-12-21 | inline Python 17, mutation harness | 65bab21 + E2 | T2b | Clean baseline passed. All 16 separate changes caused failures or errors in the scratch suite | exploratory, synthetic |

[P] E2 is SHA-256 `4a6602d6f898ba087677761efbf7b79c4ff1b8c4d1158cfda0473c393357bb2c`
of the E1 file order followed by `seal.py`. The preceding draft used the E1
order alone. Test fixture hashes for `tests/test_extract.py` were
`2fabad6506bd2007d116b2e8769dd34998bc7f59a93be2afb32ae818b2ff0826`
(T2a) and `c0e30764d39328261df4907eb31ed83da9d7c17ad811be0eb9bf8a3c3449203d`
(T2b). The two scratch runs each executed the unmodified suite and one
suite per change, in this order.

| Case | Deliberate change | T2a | T2b |
|---|---|---|---|
| 1 | Move first 2018 page | detected | detected |
| 2 | Rename mechanism | detected | detected |
| 3 | Pass unfiltered paths | detected | detected |
| 4 | Omit footer multiplicity guard | detected | detected |
| 5 | Omit missing-cell guard | detected | detected |
| 6 | Omit table-count guard | detected | detected |
| 7 | Allow duplicate indices | detected | detected |
| 8 | Skip page coverage | detected | detected |
| 9 | Skip JSONL round-trip | detected | detected |
| 10 | Accept unknown event types | detected | detected |
| 11 | Skip annual row count | missed | detected |
| 12 | Skip date-year check | detected | detected |
| 13 | Use incorrect Turkish I mapping | detected | detected |
| 14 | Disable line-wrap repair | detected | detected |
| 15 | Remove kişi from casualty grammar | detected | detected |
| 16 | Add validation year to defaults | detected | detected |

[P] O2 and D2 refer to the following local files under `data/processed/`.

| File | SHA-256 |
|---|---|
| `ek1_2018.jsonl` | `39a3cf2f656c26439713ba2f26dc3033b252fbf2d5600f61f9f6d31c2bf6d9e4` |
| `ek1_2019.jsonl` | `aa8a0cad484946817dc493937102c30d715f9e5286e9d69c46e37ce18ceb9b44` |
| `ek1_2020.jsonl` | `63af934a950ca855d2ed35fb72f16038d39d10a9557f36ac402fae2f2d575ced` |
| `ek1_2021.jsonl` | `a149959a3fb170da77aa3dd72a786b6f0180f51ad6f7e29b042af9b9dfd51cfa` |
| `ek1_2022.jsonl` | `ad8c9a42520c2cfbce1268486dff99087401edf3017befd6df56a55625dd402e` |
| `ek1_diff_2018_2022.jsonl` | `df8e20615bd8ecf996f1e38f1e5fa6a0c0c2928cfbe75dc1e1f3857046792f27` |

## Review addendum and Stage B • 2026-12-22

[U] The author supplied the following review history. O2 and Five refer
to the five SHA-256 records in the tables above. The precise subset of
development files used by the reviewer was not independently checked.

| Date | Operation | Base | Inputs | Scope | Status |
|---|---|---|---|---|---|
| 2026-12-20 | Review addendum to the aggregate diagnostics above | 65bab21 + E1 | Six and O1 | Additional 2025 aggregates included company-word overlap counts per column, characters outside the table area and pdfplumber table and row counts | exploratory, read-only |
| 2026-12-22 | Reviewer, working tree | 65bab21 + E2 | Development period only, Five/O2 | Working-tree review before Stage A. No 2025 file opened | exploratory, read-only |
| 2026-12-22 | Reviewer, Stage A commits | f183eaf and 49d2f5a | Development period only, Five/O2 | Review after local commits. No 2025 file opened | exploratory, read-only |

[P] Stage B engineering runs used Python 3.10.14, PyMuPDF 1.27.2.3 and
pdfplumber 0.11.9 for the independent reader. Checks of source versions
and Git status were administrative. The data and test runs follow.

| Date | Script | Base | Inputs | Purpose and outcome | Status |
|---|---|---|---|---|---|
| 2026-12-22 | inline Python 18 | 1bd7f45 | Five and O2 | Verify input hashes and locate expected event totals in report text | exploratory |
| 2026-12-22 | inline Python 19 | 1bd7f45 | Five and O2 | Compare pdfplumber cells. Exact agreement on 2018–2021. A single-table assumption failed on all 23 pages in 2022 | exploratory |
| 2026-12-22 | inline Python 20 | 1bd7f45 | 2022 PDF | Inspect grid dimensions on pages 22, 42 and 44. Separate a 3-column grid from the 13-column appendix | exploratory |
| 2026-12-22 | `python -B -m src.extract.qa`, first draft | 1bd7f45 + B6a | Five and O2 | All raw cells matched O2. Strict reader comparison stopped on three differences in 2022 | exploratory |
| 2026-12-22 | inline Python 21 | 1bd7f45 + B6a | 2022 PDF and O2 | Compare eight x tolerances. Same three whitespace insertions throughout | exploratory |
| 2026-12-22 | inline Python 22 | 1bd7f45 + B6a | 2022 PDF and O2 | Confirm one internal ASCII space in each of three combined location cells. No text displayed | exploratory |
| 2026-12-22 | `python -B -m src.extract.qa`, revised | 1bd7f45 + B6b | Five and O2 | 28,051 identical raw cells against O2, 2,200 status changes only. Second reader had three whitespace-only differences, zero others. No output files replaced | exploratory |

[P] B6a and B6b identify SHA-256 of concatenated `src/extract/*.py` in
filename order, respectively
`2954e02d284d5822322ba6eb67a519922445051f425a90d24c0b0b655b27279a`
and `b8f275910dc25f442f70bd91113539e691c0d807421113d9dffd59a4685372e9`.

### Stage B synthetic tests • 2026-12-22

[P] The tests use disposable Git repositories, synthetic inputs and a fake
age program on PATH. The Git queries and encryption subprocess calls run
without mocking those functions. The fake program cannot establish real
key custody or validate real encryption. The project repository received
no tag and the actual validation files were never accessed.

| Date | Script | Base | Synthetic inputs | Purpose and outcome | Status |
|---|---|---|---|---|---|
| 2026-12-22 | `unittest discover -s tests -f` | 0277089 + B7a | B7a | Stopped at test 23. Fixture field order disagreed with the canonical manifest | exploratory, synthetic |
| 2026-12-22 | `unittest discover -s tests -f` | 0277089 + B7b | B7b | Correct the synthetic fixture order. All 34 tests passed | exploratory, synthetic |
| 2026-12-22 | `unittest discover -s tests -f` | 0277089 + B7c | B7c | Add an unrelated tag-history test and distinguish recipient changes before and after encryption. All 35 tests passed | exploratory, synthetic |
| 2026-12-22 | `tests/mutations.py` | 0277089 + M1 | B7c | Baseline passed, 66 targeted changes detected. Harness stopped before digit-wrap because a source pattern was ambiguous | exploratory, synthetic |
| 2026-12-22 | `tests/mutations.py` | 0277089 + M2 | B7c | Narrow the digit-wrap anchor. Clean baseline passed. All 69 mutations were detected, including 49 in the sealing module. No survivors | exploratory, synthetic |

[P] The mutation runs include one clean suite and one selected-test
invocation for each listed mutation reached in the harness, in harness
order. All child runs inherit their parent date, base, input and status.
The fixture hashes below cover `test_extract.py` followed by `test_seal.py`.
M1 and M2 hash the respective harness files.

| Key | SHA-256 |
|---|---|
| B7a | `9ef8242939928a27712528d2b45b4eaeace2101737764a3436a43948b25b6977` |
| B7b | `7d4ffa56b31cebd250d544c587c71c38fd90017f988d3e42d2c969b19bc005d2` |
| B7c | `d67a4e79a2b40d9177f9f8b4e3312b380c8358925f282ce116f0cfd1b63b1e65` |
| M1 | `fe5699f298eaaae744095d6f4a92a55ac48614a6a3bea94781e2d2c746cf5c12` |
| M2 | `1c9c13552b59b178489ecc89fd59c68a3380ecc754ffb908024ee37c27be1731` |

## 2026-12-22 • Third review and key setup

[U] Independent review supplied by the author. Five and O2 refer to the
input hashes above. The reviewer used no 2025 file and installed nothing.
The exact scratch and synthetic fixture hashes were not supplied.

| Date | Command or operation | Base | Inputs | Purpose and outcome | Status |
|---|---|---|---|---|---|
| 2026-12-22 | Third independent review | 49d2f5a..08fba50 | Five and O2, 2018–2022 only | Read-only review. Three major issues, verdict REVISE BEFORE STAGE C | exploratory |
| 2026-12-22 | Reviewer, exact pdfplumber comparison | 49d2f5a..08fba50 | 2022 PDF and O2 | 7,628 exact, three whitespace-only, zero other. The earlier 37,866-cell comparison ignored whitespace | exploratory |
| 2026-12-22 | Reviewer, grammar probes | 08fba50 | Synthetic phrases | Reproduce false counts due to negation and non-death labels | exploratory, synthetic |
| 2026-12-22 | Reviewer, mutation suite | 08fba50 | Scratch copy | Six of 17 mutations survived. Verification checkout, two version-pin calls, source scope, input timing and recipient length required tests | exploratory, synthetic |
| 2026-12-22 | Setup assistant, age installation | 08fba50 | Archive and binaries below | Install the official Darwin arm64 release in the user's local bin directory | administrative |
| 2026-12-22 | Setup assistant, age-keygen | 08fba50 | No incident data | Two default PQ identities discarded before use, then two classic identities generated | administrative |
| 2026-12-22 | Setup assistant, synthetic age custody test | 08fba50 | Synthetic string, hash not supplied | 22:15 +0300, both keys verified | exploratory, synthetic |
| 2026-12-22 | `shasum -a 256`, `age --version`, `age-keygen --version` | 08fba50 | Local binaries below | Verify the installed binaries on a process-local PATH. No private identity access | administrative |

[U] The setup assistant reported downloading `age-v1.4.0-darwin-arm64.tar.gz`
from the [official age v1.4.0 release](https://github.com/FiloSottile/age/releases/tag/v1.4.0)
and matching the archive digest published by GitHub. [P] The local tools
in `~/.local/bin/` both reported v1.4.0 and matched the supplied binary hashes.

| Artifact | SHA-256 |
|---|---|
| Archive [U] | `4df1e454ac5385da12332df159e74c1c834cd59aac80dc084d0dcac3a9ce4876` |
| age [P] | `07af3c9eb6db71ff3a59ab89a08fa7af08bd80bbf4d8295b1c5fe0a61de2dc81` |
| age-keygen [P] | `950cb06b5860ead929d6723d71e9aa126ff6a70f49ed3c7084a1e416dd78f152` |

[U] According to the setup record, the first two default post-quantum
keys were deleted unused. The extractor accepts classic X25519 recipients,
so two independent identities were generated with `age-keygen -pq=false`.
The private identities reside under `~/.kmo-age/` on internal storage
(directory mode 700, files 600). The setup assistant reported that
age v1.4.0 emits a quantum warning on stderr for classic recipients.
The synthetic custody proof encrypted to both recipients and verified
each identity separately at 22:15 +0300 on 2026-12-22. The recorded
outcome was **both keys verified**. No 2025 data were used.
Private identities and the archive were not inspected in this revision.

The author removed the author-only custody restriction on 2026-12-22.
Assistants may install age, generate keys and run the synthetic custody
check. Secret lines must never be printed, logged or committed.
No key material is included here.

## 2026-12-22 • Pre-tag revision runs

[P] Commands used `/opt/anaconda3/bin/python3 -B`, abbreviated below as
`python -B`. The environment check gave Python 3.10.14, Unicode 13.0.0,
PyMuPDF 1.27.2.3, MuPDF 1.27.2 and Darwin arm64, macOS 15.6.1.
The revision identifier is the local commit containing the working tree
tested on top of the listed base. All tests were synthetic. The only
real-data run was read-only QA on Five and O2 with pdfplumber 0.11.9.

| Date | Command | Base + revision | Inputs | Outcome | Status |
|---|---|---|---|---|---|
| 2026-12-22 | `python -B -m unittest discover -s tests -p test_extract.py` | 08fba50 + c7a8315 | T-C1 | 15 passed, including synthetic negation and non-death phrases | exploratory, synthetic |
| 2026-12-22 | `python -B -m src.extract.qa` | 08fba50 + c7a8315 | Five and O2 | All raw UTF-8 strings matched in memory. No files replaced. See aggregates below | exploratory |
| 2026-12-22 | `python -B -m unittest discover -s tests -p test_seal.py -k environment` | c7a8315 + 2807582 | T-C2 | Two tests passed, including separate version substitutions | exploratory, synthetic |
| 2026-12-22 | `python -B -m unittest discover -s tests -p test_seal.py` | 2807582 + b87e855 | T-C3 | 23 passed, including exact verification diagnostics | exploratory, synthetic |
| 2026-12-22 | `python -B -m unittest discover -s tests -p test_seal.py` | b87e855 + fa4f5a8 | T-C4 | 25 passed, including synchronization order and failure | exploratory, synthetic |
| 2026-12-22 | `python -B -m unittest discover -s tests` | fa4f5a8 + 6409ec6 | T-C5 | 43 passed | exploratory, synthetic |
| 2026-12-22 | `python -B tests/mutations.py` | fa4f5a8 + 6409ec6 | T-C5 and H-C5 | Clean baseline passed, 96 detected, 66 in seal.py, zero survivors. Each guard and targeted rerun follows harness order and inherits the parent date, base, data and status | exploratory, synthetic |
| 2026-12-22 | `python -B`, inline local link check | 6409ec6 + 6231603 | Both READMEs at 6231603 | Seven relative link targets resolved | administrative |

[P] T-C1 hashes `test_extract.py`. T-C2 through T-C5 hash the concatenation
of `test_extract.py` and `test_seal.py`. H-C5 hashes `tests/mutations.py`.

| Key | SHA-256 |
|---|---|
| T-C1 | `565c8e5fd89003bedd3f1dfd0c8e661fee3cb31fdcf48c62fe532a085ec97640` |
| T-C2 | `6372eb20468c9a524dcf3fc441abed09386ff40e8ddaa8df9b21909af24637d6` |
| T-C3 | `11245e051927ada9ce14a86ce649b7cccca3ad8d5ca02d1594ba404f131fdc50` |
| T-C4 | `5d0c84f8f766d387362bda42205c716249d10424f8980f906eee0c68c9406878` |
| T-C5 | `4a736a52a59d36d869ae751a3fc81e43924e1f1c80f5f31700c0eab3a7a5b8b9` |
| H-C5 | `ebd91f5ede5a5c87d2b2a96f711db924cad464d3d3ab8b6d3c4befa5b0468556` |

[P] C1 used synthetic phrases and 2018–2022 data only. The prior
2025 aggregate word-frequency disclosure still applies. Only
`casualty_parse_status` differed from O2, changing 2,200 unparsed values to
placeholders. Partial and unparsed counts were both zero in every year.
Death and injury columns are annual transcription checks, with no adjustments.
All three pdfplumber differences were whitespace only.

| Year | Identical raw | Parsed | Placeholder | Table deaths / injuries | Text deaths / injuries | Reader differences |
|---|---:|---:|---:|---|---|---:|
| 2018 | 3,924 | 48 | 388 | 25 / 76 | 25 / 72 | 0 |
| 2019 | 5,951 | 58 | 483 | 30 / 134 | 30 / 134 | 0 |
| 2020 | 5,423 | 60 | 433 | 29 / 239 | 29 / 239 | 0 |
| 2021 | 5,122 | 47 | 347 | 18 / 114 | 8 / 103 | 0 |
| 2022 | 7,631 | 38 | 549 | 22 / 139 | 22 / 139 | 3 |
| Total | 28,051 | 251 | 2,200 | 124 / 702 | 114 / 687 | 3 |

## Stage C seal • 2026-12-22

| Date | Operation | Base | Inputs | Outcome | Status |
|---|---|---|---|---|---|
| 2026-12-22 | Step 0 preconditions + `python -B -m unittest discover -s tests` | 61c648e | synthetic | 43 tests passed; runtime, tool and recipient hashes matched | administrative |
| 2026-12-22 | `git tag -a ek1-v1.0` | 61c648e | — | tag object f1e409e2…, 22:57:16 +0300 | administrative |
| 2026-12-22 | `python -B -m src.extract --seal-2025` | ek1-v1.0 | kmo2025.pdf bb9e36d1…; legacy 30838ae7… | 22:57:39 +0300. Restored 398, changed 0. Statuses 94/5/3/653. Totals (20, 180) vs (20, 173). CSV a87661c8… | validation seal, locked |
| 2026-12-22 | post-seal file checks | ek1-v1.0 | sealed artifacts | header, modes 600, ignore policy, legacy removed, no tmp | administrative |
| 2026-12-22 | `python -B -m src.extract --verify-2025` | ek1-v1.0 | kmo2025.pdf in memory | MATCH | validation check, read-only |
| 2026-12-22 | fifth independent review | D1 parent + artifacts | manifest, digest, git metadata | consistent; no 2025 input opened | read-only |

[P] SHA-256 of the two files recorded in D1 (`18fb1ca`)

| File | SHA-256 of file contents |
|---|---|
| `kmo_2025.sha256` | `425e04b0b6c8409166bc3a5a1516ffbfbe6d62620f7217d0a5259c051ef5ac73` |
| `kmo_2025.manifest` | `8d9b06d7a8e1052d8c827b04e73b763c5afa0abee0dccfb4fda0fdfbda9eab9b` |

[P] The seal printed 398 restored cells in aggregate. [U] The split
into 363 company and 35 casualty cells comes from the author's Stage D
instructions and was not independently recomputed. Status counts above
follow the order parsed, partial, unparsed, placeholder.

[P] Correction (2026-12-23) — The seal displayed only 398 restored cells. The reviewer's 2026-12-20 in-memory count of withheld fields in the legacy 2025 run gave 363 company + 35 casualty = 398. The 2025 schema has no Diğer column, so these were the only withheld fields.

| Date | Operation | Base | Inputs | Outcome | Status |
|---|---|---|---|---|---|
| 2026-12-22 | Push `main` and `ek1-v1.0` | b5f7b4d | main b5f7b4d, annotated tag ek1-v1.0 at 61c648e | [P] Both refs were pushed before the rename to `heat-and-industrial-fires-turkiye`. The old URL redirects. | administrative |
| 2026-12-23 (logged) | Sixth independent review | b5f7b4d | Stage D commits 18fb1ca, 2549363 and b5f7b4d | Reviewed the Stage D commits without opening any 2025 input. | read-only |

## Stage E • 2026-12-23

| Date | Operation | Base | Inputs | Outcome | Status |
|---|---|---|---|---|---|
| 2026-12-23 | `python -B -m unittest discover -s tests` | 2f6e970 | synthetic | 51 passed | synthetic |
| 2026-12-23 | `python -B tools/casualty_review.py --count` | 2f6e970 (src = ek1-v1.0) | kmo2025.pdf in memory; sealed digest a87661c8… | 94/5/3/653; partial+unparsed 8; flagged parsed 0 | adjudication, aggregate |
| 2026-12-23 | seventh independent review | 2f6e970 | code, tests, 17 synthetic mutations | PASS; 10 caught, 3 equivalent, 4 backed-up gaps; no 2025 input | read-only |
| 2026-12-23 | `python -B tools/casualty_review.py --list` | 2f6e970 | kmo2025.pdf in memory | 8 references (page/row/status only) | adjudication, references |
| 2026-12-23 | `python -B tools/casualty_review.py --template` | 2f6e970 | kmo2025.pdf in memory | 8 rows, mode 600, SHA-256 678e20b3550bfb96d3cd6ce9f34d860df32b30f4c988babedbcb55169ff54143 | adjudication, references |
