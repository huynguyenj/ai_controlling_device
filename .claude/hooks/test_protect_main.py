"""Test cho hook bảo vệ nhánh chính."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from protect_main import decide

HOOK_PATH = Path(__file__).with_name("protect_main.py")
FEATURE = "feature/actions-open-app"


@pytest.mark.parametrize(
    "command",
    [
        "git commit -m 'x'",
        "git pull",
        "git merge feature/ui-tray",
        "git reset --hard HEAD~1",
        "git cherry-pick abc",
        "cd src && git commit -m x",
        "git add a.py; git commit -m x",
        "git add a.py\ngit commit -m x",
    ],
)
@pytest.mark.parametrize("branch", ["main", "master"])
def test_changing_protected_branch_is_denied(command: str, branch: str) -> None:
    assert decide(command, branch)[0] == "deny"


@pytest.mark.parametrize(
    "command",
    [
        "git push origin main",
        "git push -u origin main",
        "git push origin +main",
        "git push origin 'main'",
        "git push origin HEAD:main",
        "git push origin HEAD:refs/heads/main",
        "git push",
        "git push --all",
        f"git push --force origin {FEATURE}",
        f"git push -f origin {FEATURE}",
        f"git push origin --delete {FEATURE}",
        "git push origin feature/ui-tray-icon",
        "git -C . push origin main",
        "git -c x=y push origin main",
        "git.exe push origin main",
        "GIT_DIR=.git git push origin main",
        'bash -c "git push origin main"',
        'powershell -Command "git push origin main"',
        "echo ok | git push origin main",
        "(git push origin main)",
        "git branch -f main HEAD",
        "git branch -M main",
        "git branch -D main",
        "git update-ref refs/heads/main HEAD",
        "git fetch origin feature/x:main",
        "git switch main",
        "git switch -C main",
        "git checkout -B main",
        "git checkout main",
        "git config user.name x",
        "git remote set-url origin x",
        "git add .",
        "git add -A",
        "git commit -am x",
        "git commit --all -m x",
        "gh pr merge 3",
        "gh api -X PUT repos/o/r/pulls/1/merge",
        "gh repo delete x",
    ],
)
def test_forbidden_command_on_feature_branch_is_denied(command: str) -> None:
    assert decide(command, FEATURE)[0] == "deny"


@pytest.mark.parametrize(
    "command",
    [
        f"git push -u origin {FEATURE}",
        f"git push origin {FEATURE}",
        "git merge origin/main",
        "git rebase origin/main",
        "git reset --hard",
        "git commit --amend",
        "git commit --no-verify -m x",
        "git branch -d feature/old-branch",
        "git stash",
        "git restore .",
        "git checkout -- a.py",
        "git clean -fd",
        "gh pr create",
        "git somethingnew",
        "rm -rf .git",
        "Remove-Item -Recurse .git",
        "echo x > .claude/settings.json",
        'echo "$(git push origin main)"',
    ],
)
def test_risky_command_on_feature_branch_asks_owner(command: str) -> None:
    assert decide(command, FEATURE)[0] == "ask"


@pytest.mark.parametrize(
    "command",
    [
        "git status",
        "git log --oneline -5",
        "git diff --staged",
        "git fetch origin",
        "git branch --show-current",
        "git branch -vv",
        "git remote -v",
        "git add src/a.py tests/test_a.py",
        "git commit -m 'feat(actions): mở ứng dụng'",
        'git commit -m "docs(project): giải thích git push origin main"',
        "git switch feature/ui-tray-icon",
        "uv run pytest",
        "ls -la",
    ],
)
def test_safe_command_on_feature_branch_has_no_decision(command: str) -> None:
    assert decide(command, FEATURE) is None


@pytest.mark.parametrize(
    "command",
    [
        "git status",
        "git fetch origin",
        f"git switch --no-track -c {FEATURE} origin/main",
        f"git switch -c {FEATURE}",
    ],
)
def test_starting_work_from_main_has_no_decision(command: str) -> None:
    assert decide(command, "main") is None


@pytest.mark.parametrize(
    "branch_name", ["update", "huy-branch", "feature/Update", "feature/unknown-do-thing"]
)
def test_badly_named_branch_is_denied(branch_name: str) -> None:
    assert decide(f"git switch -c {branch_name}", "main")[0] == "deny"


def run_hook(stdin_text: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HOOK_PATH)],
        input=stdin_text,
        capture_output=True,
        text=True,
        check=False,
    )


def test_script_reads_branch_from_repository(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", "-b", "main", str(tmp_path)], check=True)
    event = {
        "tool_name": "Bash",
        "tool_input": {"command": "git commit -m x"},
        "cwd": str(tmp_path),
    }
    output = json.loads(run_hook(json.dumps(event)).stdout)["hookSpecificOutput"]
    assert (output["hookEventName"], output["permissionDecision"]) == ("PreToolUse", "deny")


def test_unreadable_input_blocks_the_call() -> None:
    assert run_hook("không phải json").returncode == 2
