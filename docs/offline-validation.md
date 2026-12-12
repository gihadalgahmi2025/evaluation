# Offline review and diagnostics

The committed checks are **source-level only**. They do not install or contact a site, and cannot verify Frappe, database integrity, permissions, visual rendering, reports, demo data or business workflows. Do not use a production site for experimental work. Legacy demo cleanup is disabled and the existing generator has not been verified safe; do not run either during this review.

## Obtain the reviewed source

The development branch for this session is `arena/3f40f915-evaluation`. On Linux, in an **existing application checkout**, first inspect changes and stop if there are modifications you have not deliberately preserved:

```sh
cd ~/frappe-bench/apps/evaluation   # replace with your actual checkout path
pwd
git status --short
git branch --show-current
git remote -v                       # do not share this output without reviewing it
```

If the working tree is clean and `origin` is the intended repository, fetch and switch without forcing anything:

```sh
git fetch origin arena/3f40f915-evaluation
git switch --track -c arena/3f40f915-evaluation origin/arena/3f40f915-evaluation
```

If that local branch already exists, use `git switch arena/3f40f915-evaluation` instead, then `git pull --ff-only origin arena/3f40f915-evaluation`. Stop and resolve any error without `--force`. Do not switch over unpreserved local work. Fetching may require your normal GitHub access configuration; never share credentials.

For an independent first-time source review (not a Bench installation):

```sh
git clone --branch arena/3f40f915-evaluation https://github.com/gihadalgahmi2025/evaluation.git evaluation-review
cd evaluation-review
```

## Run offline checks

From the repository root:

```sh
python3 -m unittest discover -s tests -v
python3 tools/check_source_metadata.py
python3 -m compileall -q evaluation tools tests
git diff --check
```

With Node installed, check JavaScript syntax without running it:

```sh
find evaluation -type f -name '*.js' -exec node --check {} \;
```

`check_source_metadata.py` parses JSON, checks local child-table and Dynamic Link selector declarations, and checks Arabic CSV row structure, duplicate keys and positional/HTML tokens. Ordinary Link targets may belong to Frappe or other apps and are not checked. These checks do not establish translation completeness or quality. `compileall` may create local ignored `__pycache__` files.

## Reviewable diagnostic summary

```sh
python3 tools/offline_diagnostics.py
```

It prints source version, branch, commit, whether the working tree is modified, and Python/Node/Bench versions where available. It does not read site configuration, credentials, records, database details or logs. Branch names and version text can themselves be sensitive; review every line before sharing. If providing additional test output or tracebacks, manually redact hostnames, usernames, paths, tokens, passwords, query parameters, record names and personal data. Do not send site configuration, database dumps or full logs.

Frappe and Bench integration results must be collected separately in a designated disposable environment. This summary does not establish what apps are installed, whether migration succeeded, or whether any runtime test passed.
