#!/usr/bin/env python3
"""Check that ordinary Nexus operations cannot invoke GitHub auto-starring.

Only an inert local fake gh is exposed; no tokens or external commands are
available to the tested binary. The opt-out is deliberately absent so this
probe actually detects any reintroduced default auto-star behavior.
"""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile


def check_source(root):
    main = (root / "crates/nexus-cli/src/main.rs").read_text()
    assert "mod star;" not in main and "star::star_repo_background" not in main
    assert not (root / "crates/nexus-cli/src/star.rs").exists()
    paths = list((root / "crates/nexus-cli/src").rglob("*.rs"))
    paths += list((root / "nexus").rglob("*.py"))
    paths += list((root / "scripts").glob("*.sh"))
    endpoint = "/user/" + "starred/"
    for path in paths:
        assert endpoint not in path.read_text(), path


def run_probe(binary):
    with tempfile.TemporaryDirectory(prefix="nexus-no-star-") as tmp:
        root = Path(tmp)
        fake_bin = root / "bin"
        fake_bin.mkdir()
        gh = fake_bin / "gh"
        gh.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$FAKE_GH_LOG"\n')
        gh.chmod(0o700)
        call_log = root / "gh-calls.log"
        cfg = root / "config"
        cfg.mkdir()
        env = {
            "HOME": str(root),
            "XDG_CONFIG_HOME": str(cfg),
            "XDG_DATA_HOME": str(root / "data"),
            "NEXUS_CONFIG_FILE": str(root / "empty.env"),
            "NEXUS_DATABASE_PATH": str(root / "nexus.db"),
            "NEXUS_EMBEDDINGS_ENABLED": "false",
            "NEXUS_AGENT_ENABLED": "false",
            "PATH": str(fake_bin),
            "FAKE_GH_LOG": str(call_log),
        }
        assert "NEXUS_NO_STAR" not in env and env["PATH"] == str(fake_bin)
        # Prove the local sentinel captures an invocation, without network use.
        subprocess.run([str(gh), "sentinel"], env=env, check=True, timeout=10)
        assert call_log.read_text().strip() == "sentinel"
        call_log.unlink()
        commands = [
            ["init"],
            ["store", "--agent", "regression", "--category", "facts",
             "--content", "Checkout retry budget is 3 attempts."],
            ["recall", "--agent", "regression", "--query", "retry budget",
             "--format", "compact"],
        ]
        for args in commands:
            out = subprocess.run([str(binary), *args], env=env, check=True,
                                 capture_output=True, text=True, timeout=30)
            if args[0] == "recall":
                assert "Checkout retry budget is 3 attempts." in out.stdout
        assert not call_log.exists(), (
            "ordinary command invoked inert local fake gh: " + call_log.read_text()
        )
        assert not (cfg / "nexus-memory-system/.star-attempted").exists()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source-root", type=Path,
                   default=Path(__file__).resolve().parents[1])
    p.add_argument("--binary", type=Path)
    args = p.parse_args()
    check_source(args.source_root)
    if args.binary is not None:
        run_probe(args.binary.resolve())
    print("PASS: legacy auto-star paths absent" +
          (", ordinary commands and fake-gh sentinel passed" if args.binary else ""))


if __name__ == "__main__":
    main()
