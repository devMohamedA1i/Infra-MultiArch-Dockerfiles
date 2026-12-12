"""Multi-arch Dockerfile templates and validation."""

from .core import TEMPLATES, list_templates, render, validate_dockerfile, validate_file

__version__ = "0.1.0"
__all__ = ["TEMPLATES", "list_templates", "render", "validate_dockerfile", "validate_file"]
