# Python 3.11 environment reproducibility protocol

This project is educational, not a medical device. Reproducing an installation is **not** the same as reproducing a model score or validating clinical utility.

## Current state (before a constraints file is merged)

- `requirements.txt` specifies **minimum versions**, not exact versions.
- `.github/workflows/tests.yml` uses Python 3.11 and installs with `python -m pip install -r requirements.txt`.
- A successful CI run therefore checks compatibility with the versions resolved **at that time**; it does not establish a frozen or reproducible environment.
- The metrics in the README are labelled as **reported coursework results**, not independently rerun results.

## Record the actual environment

Run from the repository root in a fresh Python 3.11 virtual environment. Do not use an environment containing unrelated packages.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python -m pytest -q
python -m compileall -q src tests scripts
python -m pip freeze --all > installed-python311.txt
python --version
python -m pip --version
```

On Windows, activate with `.venv\Scripts\activate` instead. Keep `installed-python311.txt` with the corresponding run record, Python patch version, OS/architecture, Git commit SHA and test output. Do not commit machine-specific paths, credentials, private index URLs, or medical data. Review the freeze output before publishing it.

## Proposed constraints workflow (tracked in issue #5)

1. Generate a reviewed, exact-version Python 3.11 constraints file from a **clean** environment. A `pip freeze` output is a snapshot of installed packages; it is not a cross-platform lockfile or a guarantee of identical wheels.
2. In CI, install with `python -m pip install -r requirements.txt -c constraints/python311.txt` only **after** the constraints file has been committed and tested. Do not introduce this command before the file exists.
3. Verify `python -m pip check`, `python -m pytest -q`, and `python -m compileall -q src tests scripts` in a clean Python 3.11 environment. Record the workflow run URL and exact resolved versions.
4. Update the constraints deliberately when dependencies change, and rerun verification. For stronger artifact reproducibility, consider hash-locked, platform-specific requirements and trusted package sources.

## Scope and limits

Offline unit tests must not download the heart-disease dataset. Running `scripts/run_project.py` is a separate, dataset-dependent experiment and requires provenance, input checksums, random seeds, split details and recorded output before numerical results can be called reproduced. Do not publish patient-level data or imply clinical validation.

See [issue #5](https://github.com/minhajul-abedin-ai/Cardiovascular-Disease-Prediction/issues/5) for the outstanding constraints implementation.
