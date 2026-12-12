from infra_multiarch_dockerfiles import list_templates, render, validate_dockerfile
from infra_multiarch_dockerfiles.cli import main


def test_templates_are_hardened():
    assert list_templates() == ["go", "node", "python"]
    for name in list_templates():
        text = render(name)
        assert validate_dockerfile(text) == []
        assert "$BUILDPLATFORM" in text
        assert ":latest" not in text


def test_validator_flags_root_single_stage():
    findings = validate_dockerfile("FROM python:latest\nCOPY . .\n")
    rules = {f.rule for f in findings}
    assert "single_stage" in rules
    assert "runs_as_root" in rules


def test_cli_render_and_validate(tmp_path, capsys):
    out = tmp_path / "Dockerfile"
    assert main(["render", "python", "--output", str(out)]) == 0
    assert main(["validate", str(out), "--fail-on-findings"]) == 0
    assert "findings: 0" in capsys.readouterr().out
