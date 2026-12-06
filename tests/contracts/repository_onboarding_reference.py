"""Local checks for repository onboarding evidence."""
from pathlib import Path
import unicodedata


def collisions(name, existing_names):
    def key(value):
        return "".join(c for c in unicodedata.normalize("NFKC", value).casefold()
                       if c.isalnum())

    return [candidate for candidate in existing_names if key(candidate) == key(name)]


def initialization_target(target, bench, home):
    directory = Path(target).resolve()
    root = Path(bench).resolve()
    if directory in (root, Path(home).resolve()) or not directory.is_relative_to(root):
        raise ValueError("expected a dedicated repository directory inside the bench")
    if any((parent / ".git").exists() for parent in (directory, *directory.parents)
           if parent.is_relative_to(root)):
        raise ValueError("target is inside an existing checkout")
    return directory


def gaps(evidence):
    required = (
        "identity", "location", "bootstrap", "canonical_caller", "genesis",
        "app_access", "branch_protection", "agent_push", "app_pr",
        "independent_ci_at_head", "human_merge", "default_branch_readback",
        "shared_intelligence",
    )
    return [field for field in required if evidence.get(field) is not True]
