"""Every JavaScript test in tests/js/ is run by the CI workflow: a new test file that is not named there fails here.
#304: the workflow runs them in two `node --test` steps that split tests/js/*.test.mjs by whether a file names Chrome
(side by side; the browser ones two at a time), and pytest on every core."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"


def runs(workflow):
    return [m.group(1).strip() for m in re.finditer(r"^\s*run:\s*(.+)$", workflow, re.M)]


def test_every_js_test_runs_in_ci():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    files = sorted(p.name for p in (ROOT / "tests" / "js").glob("*.test.mjs"))
    assert files
    lines = runs(workflow)
    if ("node --test $(grep -iL chrome tests/js/*.test.mjs)" in lines
            and "node --test --test-concurrency=2 $(grep -il chrome tests/js/*.test.mjs)" in lines):
        return                                          # -L and -l of one grep: every file exactly once, the new ones too
    missing = [f for f in files if f"tests/js/{f}" not in workflow]
    assert not missing, f"not run in .github/workflows/tests.yml: {missing}"


def test_pytest_runs_on_every_core_and_nothing_is_skipped_by_the_workflow():
    lines = runs(WORKFLOW.read_text(encoding="utf-8"))
    pytest = [r for r in lines if "pytest" in r]
    assert pytest == ["uv run --no-sync pytest -q -n auto"], pytest   # no -k, no --deselect, no ignored folder
    assert not any(re.search(r"--test-(skip|only|name-pattern)", r) for r in lines)
