"""Every JavaScript test in tests/js/ is run by the CI workflow: a new test file that is not named there fails here."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_every_js_test_runs_in_ci():
    workflow = (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    files = sorted(p.name for p in (ROOT / "tests" / "js").glob("*.test.mjs"))
    assert files
    missing = [f for f in files if f"tests/js/{f}" not in workflow]
    assert not missing, f"not run in .github/workflows/tests.yml: {missing}"
