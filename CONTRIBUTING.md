# Contributing to LogArchFit

Use synthetic fixtures and run the test suite as an unprivileged user on
Linux or macOS. Report context that another contributor can reproduce,
including Python version, codec profile, mode, sample size and seed. Redact
private paths, credentials and log contents.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt -e '.[codecs]'
ruff check src scripts tests
mypy src
pytest --cov --cov-report=term-missing --cov-fail-under=90
bandit -q -r src
```

Record licenses and authorizations for any external code, dataset or assets
before contributing them. Contributions intended for the project are licensed
under Apache-2.0, subject to the contributor's authority to license them.
Describe reproducible results and known limitations in reviews.
