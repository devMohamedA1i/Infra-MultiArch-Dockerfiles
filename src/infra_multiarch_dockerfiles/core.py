"""Hardened multi-architecture Dockerfile templates and validator."""
# ruff: noqa: E501

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

TEMPLATES = {
    "python": """FROM --platform=$BUILDPLATFORM python:3.12-slim AS builder\nWORKDIR /build\nCOPY pyproject.toml README.md LICENSE ./\nCOPY src ./src\nRUN python -m venv /opt/venv && /opt/venv/bin/pip install --quiet --upgrade pip && /opt/venv/bin/pip install --quiet .\n\nFROM --platform=$TARGETPLATFORM python:3.12-slim AS runtime\nENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PATH="/opt/venv/bin:$PATH"\nRUN groupadd --system app && useradd --system --gid app --home-dir /app --shell /usr/sbin/nologin app\nWORKDIR /app\nCOPY --from=builder /opt/venv /opt/venv\nUSER app\n""",
    "node": """FROM --platform=$BUILDPLATFORM node:22-alpine AS builder\nWORKDIR /build\nCOPY package.json package-lock.json ./\nRUN npm ci --no-audit --no-fund\nCOPY tsconfig.json ./\nCOPY src ./src\nRUN npm run build\n\nFROM --platform=$TARGETPLATFORM node:22-alpine AS runtime\nENV NODE_ENV=production\nRUN addgroup -S app && adduser -S app -G app\nWORKDIR /app\nCOPY --from=builder /build/dist ./dist\nCOPY --from=builder /build/package.json ./package.json\nUSER app\n""",
    "go": """FROM --platform=$BUILDPLATFORM golang:1.23-alpine AS builder\nWORKDIR /src\nCOPY go.mod go.sum ./\nRUN go mod download\nCOPY . .\nRUN CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -trimpath -ldflags=\"-s -w\" -o /out/app .\n\nFROM --platform=$TARGETPLATFORM scratch AS runtime\nCOPY --from=builder /out/app /app\nUSER 10001:10001\nENTRYPOINT [\"/app\"]\n""",
}


@dataclass(frozen=True, slots=True)
class Finding:
    rule: str
    message: str

    def to_dict(self):
        return {"rule": self.rule, "message": self.message}


def list_templates():
    return sorted(TEMPLATES)


def render(template):
    try:
        return TEMPLATES[template]
    except KeyError:
        raise ValueError(f"unknown template: {template}") from None


def validate_dockerfile(text):
    findings = []
    if text.count("FROM ") < 2:
        findings.append(Finding("single_stage", "use a multi-stage build"))
    if "$BUILDPLATFORM" not in text:
        findings.append(
            Finding("missing_build_platform", "pin builder with --platform=$BUILDPLATFORM")
        )
    if "$TARGETPLATFORM" not in text and "$TARGETOS" not in text:
        findings.append(
            Finding("missing_target_platform", "pin runtime with --platform=$TARGETPLATFORM")
        )
    if (
        "USER app" not in text
        and "USER 10001" not in text
        and "adduser" not in text
        and "useradd" not in text
    ):
        findings.append(Finding("runs_as_root", "create and switch to a non-root user"))
    if ":latest" in text:
        findings.append(Finding("unpinned_latest", "pin base image versions"))
    if "AS builder" not in text:
        findings.append(Finding("missing_builder_stage", "name the builder stage"))
    return findings


def validate_file(path):
    return validate_dockerfile(Path(path).read_text(encoding="utf-8"))
