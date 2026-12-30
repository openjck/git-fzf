import argparse

from git_fzf.lib.utils.shell import run

from .InteractiveCommand import InteractiveCommand


class InteractiveSwitchCommand(InteractiveCommand):
    def __init__(self):
        super().__init__(
            no_candidates_message=(
                "your repository does not have any branches with commits yet"
            ),
            enable_multi_select=False,
        )

        self.parser = argparse.ArgumentParser()
        self.parser.add_argument("-a", "--all", action="store_true")
        self.parser.add_argument("-r", "--remotes", action="store_true")
        self.parser.set_defaults(all=False, remotes=False)
        self.args = self.parser.parse_args()
        self.remote_branches = {}

    def _derive_local_branch(self, full_ref, remotes):
        ref_tail = full_ref.removeprefix("refs/remotes/")
        for remote in remotes:
            prefix = f"{remote}/"
            if ref_tail.startswith(prefix):
                return ref_tail.removeprefix(prefix)
        if "/" in ref_tail:
            return ref_tail.split("/", 1)[1]
        return ref_tail

    def get_candidates(self):
        if self.args.all:
            ref_prefixes = ["refs/heads", "refs/remotes"]
        elif self.args.remotes:
            ref_prefixes = ["refs/remotes"]
        else:
            ref_prefixes = ["refs/heads"]

        remotes = []
        if "refs/remotes" in ref_prefixes:
            remotes = sorted(
                run("git remote", capture_output=True).splitlines(),
                key=len,
                reverse=True,
            )

        output = run(
            "git for-each-ref --format=%(refname):%(refname:short):%(symref) "
            + " ".join(ref_prefixes),
            capture_output=True,
        )

        candidates = []
        self.remote_branches = {}
        for line in output.splitlines():
            full_ref, short_name, symref = line.split(":", 2)
            if symref:
                continue
            candidates.append(short_name)
            if full_ref.startswith("refs/remotes/"):
                self.remote_branches[short_name] = self._derive_local_branch(
                    full_ref,
                    remotes,
                )
        return candidates

    def affect_selected(self, selected):
        if selected in self.remote_branches:
            local_branch = self.remote_branches[selected]
            run(f"git switch --no-track --create {local_branch} {selected}")
        else:
            run(f"git switch {selected}")
