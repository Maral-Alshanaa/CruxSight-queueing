from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_layout_exists():
    for p in ["README.md", ".gitignore", "requirements.txt", "Makefile",
              "docs/SPEC.md", "docs/PROTOCOL.md", "docs/STATE.md", "docs/DECISIONS.md",
              "src/.gitkeep", "experiments/.gitkeep", "results/.gitkeep", "notebooks/.gitkeep"]:
        assert (ROOT / p).exists(), f"missing {p}"


def test_trivial():
    assert 1 + 1 == 2
