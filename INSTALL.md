# Installing Nova

Current stable version: Nova 0.3.0.

## From a local clone

```bash
cd Nova
python3 -m pip install -e .
```

This installs the `nova` and `novabook` commands into your current Python environment so you can run them from your terminal.

## From a source distribution

```bash
cd Nova
python3 -m pip install .
```

## Verify the install

```bash
nova --help
nova version
novabook --no-open
```

Expected version output:

```text
Nova 0.3.0
```
