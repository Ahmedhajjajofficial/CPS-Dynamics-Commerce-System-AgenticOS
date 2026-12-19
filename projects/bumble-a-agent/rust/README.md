# Bumble native extension

Optional PyO3 module exposing a small, validated dense-vector cosine primitive. The Python package transparently falls back when this extension is not installed.

From the repository root:

```bash
python -m venv .venv
. .venv/bin/activate
pip install maturin
maturin develop --manifest-path rust/Cargo.toml
python -c "import bumble_native; print(bumble_native.runtime_version())"
```

The Rust extension is not yet used by the orchestrator scheduler. Expand native coverage only after profiling demonstrates a real hot path.
