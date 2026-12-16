"""Exit status of the user-facing Council REPL command."""

from pathlib import Path

from ruwritingstyles.cli import main


ROOT = Path(__file__).resolve().parents[1]


def test_repl_without_a_council_returns_failure(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("RWS_WORKSPACE", str(ROOT))
    monkeypatch.setenv("RWS_OFFLINE", "1")

    def unexpected_prompt(_):
        raise AssertionError("REPL must not start without council.json")

    monkeypatch.setattr("builtins.input", unexpected_prompt)
    status = main(["repl", str(tmp_path), "--provider", "mock"])

    assert "council.json not found" in capsys.readouterr().out
    assert status == 1


def test_repl_with_a_council_returns_success_on_exit(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("RWS_WORKSPACE", str(ROOT))
    monkeypatch.setenv("RWS_OFFLINE", "1")
    (tmp_path / "council.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr("builtins.input", lambda _: "/exit")

    status = main(["repl", str(tmp_path), "--provider", "mock"])

    assert "REPL session ended." in capsys.readouterr().out
    assert status == 0
