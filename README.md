# infra-multiarch-dockerfiles

Hardened, non-root, multi-stage arm64/amd64 Dockerfile templates for Python, Node, and Go.

Built in Python for DevOps, application security, and backend infrastructure—container-ready, auditable, and tested offline.

## Problem

Copy-pasted Dockerfiles run as root, pin nothing, and rebuild natively for the wrong architecture. These templates standardise platform pinning and least-privilege runtime images.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Render a Python template:

```bash
infra-multiarch-dockerfiles render python --output Dockerfile
```

3. Validate it:

```bash
infra-multiarch-dockerfiles validate Dockerfile --fail-on-findings
```

## Architecture

Builders pin `$BUILDPLATFORM`; runtimes pin `$TARGETPLATFORM` (or Go cross-compile vars). Builder stages are separated, caches are disabled where relevant, and runtimes switch to `app`/UID 10001 with no shell in the Python image.

## Usage

```python
from infra_multiarch_dockerfiles import render, validate_dockerfile

print(validate_dockerfile(render("node")))
```

CLI commands: `list`, `render {python,node,go} [--output PATH]`, and `validate PATH [--json] [--fail-on-findings]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
