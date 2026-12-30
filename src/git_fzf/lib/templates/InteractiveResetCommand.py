import os

from git_fzf.lib.utils.git import get_repo_root
from git_fzf.lib.utils.shell import run

from .InteractiveCommand import InteractiveCommand


class InteractiveResetCommand(InteractiveCommand):
    def __init__(self):
        super().__init__(
            no_candidates_message="you do not have any files to reset",
            enable_multi_select=True,
        )

    def get_candidates(self):
        repo_root = os.path.realpath(get_repo_root())
        cwd = os.path.realpath(os.getcwd())
        staged = run(
            "git diff --name-only --staged",
            capture_output=True,
        ).splitlines()
        intent_to_add = run(
            "git diff-files --name-only --diff-filter=A",
            capture_output=True,
        ).splitlines()
        paths = sorted(set(staged + intent_to_add))
        return [
            os.path.relpath(os.path.join(repo_root, path), cwd)
            for path in paths
        ]

    def affect_selected(self, selected):
        run(f"git reset {' '.join(selected)}")
