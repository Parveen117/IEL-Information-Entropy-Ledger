# IEL-1: Don't Trust the Ledger. Replay It.

A local audit trail whose recorded transitions and SHA-256 links anyone can recompute from a copy. No mining, tokens, or consensus are needed to check that local record.

<!-- research-ecosystem:start -->
**Two different events can leave exactly the same state. Can you still tell which happened?**

Starting from the same state, effect values 123 and 124 both add 12 to the ledger's entropy counter. [IEL's update rule](iel1_core.py) explains why. [IEL](iel1_storage_v2.py) preserves the difference by recording the transition and its hash for replay.

[Recognition Kernel results](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/main/README_RESULTS.md) · [Repository map](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/main/PUBLIC_REPOSITORY_MAP.md) · [AI reading guide](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/main/AI_RESEARCH_GUIDE.md)
<!-- research-ecosystem:end -->

[![Ledger verification](https://github.com/Parveen117/IEL-Information-Entropy-Ledger/actions/workflows/ledger-verification.yml/badge.svg?branch=main)](https://github.com/Parveen117/IEL-Information-Entropy-Ledger/actions/workflows/ledger-verification.yml?query=branch%3Amain)

## What this is NOT

- **Not a blockchain or cryptocurrency.** There is no peer-to-peer network, consensus, mining, token, or proof of work.
- **Not a Bitcoin replacement.** It addresses verification of a local audit record, not agreement among competing writers.
- **Not a distributed system.** The current implementation writes to a local folder and has no concurrent-writer coordination.
- **Not a general-purpose database or an authority for real-world facts.** It records transitions and file hashes; it cannot certify that an input was true or that a timestamp was trustworthy.

## What this IS

- A local sequence of entries, each linked to the previous entry by a SHA-256 hash.
- A verifier that replays the sequence, recalculates its state and hashes, and checks the saved final state.
- A way to record a file's SHA-256 fingerprint so someone who has the file can compare its bytes with the recorded fingerprint.

## The one idea

**You do not have to take a local record's internal consistency on trust: replay it.** The reader can recompute how each entry follows from the previous one, using the public rules and code. A successful replay says the supplied sequence is internally consistent; it does not establish that the inputs were true, that an event happened at the claimed time, or that an older version was never replaced. For that last question, keep an authenticated copy of a previous commit hash outside the ledger.

<!-- patent-status-notice:start -->
> **Patent pending — rights reserved.** The repository owner confirms filed PCT and/or provisional patent applications in the related invention portfolio. This notice applies to subject matter supported by the applicable pending filings. Public disclosure is not intended to waive patent rights. Existing licences and permissions remain effective. See [PATENT_NOTICE.md](PATENT_NOTICE.md).
<!-- patent-status-notice:end -->

## Try it

Python 3.12 is used in the repository's verification workflow. From the repository root:

```bash
python iel1_cli_v2.py verify --dir demo_ledger

python iel1_cli_v2.py init --dir my_ledger --I 42
python iel1_cli_v2.py commit-effect --dir my_ledger --effect 123 --note "demo"
python iel1_cli_v2.py commit-file --dir my_ledger --file sample_evidence.txt --note "file proof"
python iel1_cli_v2.py verify --dir my_ledger
python iel1_cli_v2.py show --dir my_ledger --tail 10
```

The file commit prints its `file_sha256`; compare it with the `sha256` in that entry's `tau.payload`. A reader with the original file can independently compute the same digest, for example:

```bash
python -c "from iel1_core import file_sha256; print(file_sha256('sample_evidence.txt'))"
```

## What verification proves

`verify` replays the supplied `ledger.jsonl`, checks entry order, previous-hash links, transition and state commitments, file-proof payload consistency, and the final `state.json`. It starts from `genesis.json` if present; otherwise it reconstructs the starting state from the first record.

By default it does **not** rehash the original files. `--strict-files` compares a referenced file only when it finds that file in the ledger's `pending/` folder; missing originals do not make verification fail. Keep the original file separately if you want to verify its bytes against a recorded digest. A locally rewritten or truncated ledger can also form a self-consistent chain, so compare against an independently retained earlier commit hash when historical continuity matters.

## The state rule

The research model records `State(I, E, θ)`: `I` stays constant, `E` increases by `1 + isqrt(abs(effect_units))`, and `θ` increases by one per accepted transition. Here `E` is a defined ledger scalar; its increase is a rule of this implementation, not a measurement of physical entropy. Transitions and states are hashed with deterministic JSON serialization and SHA-256; the records are appended to a local JSONL file.

## Files

- `iel1_core.py` — state, transition, hashing, and file-digest rules.
- `iel1_storage_v2.py` — local append and verification logic, including optional Merkle batch commits.
- `iel1_cli_v2.py` — command-line interface.
- `sample_evidence.txt` and `demo_ledger/` — reproducible public examples.

> **Research record:** [Dated snapshot, content hashes and archive links](RESEARCH_PROVENANCE.md) · [Canonical repository governance](GOVERNANCE.md). Cite the exact version used.

## Status and scope

This is an experimental research release: a local audit-trail implementation, not a production security, financial, identity, trusted timestamp, or legal-finality system. See [SECURITY.md](SECURITY.md) for the security boundary.

The public release excludes complete patent specifications, unpublished claim strategy, private notebooks and ledgers, confidential research files, local paths, credentials, keys, deployment configuration, and undisclosed hardware embodiments. See [PATENT_NOTICE.md](PATENT_NOTICE.md) and [docs/PUBLIC_RELEASE_BOUNDARY.md](docs/PUBLIC_RELEASE_BOUNDARY.md).

Publication and citation name: **Monty Dabas**. Legal rights holder: **Parveen**. Release label: `v1.0.0`.
