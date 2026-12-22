#!/usr/bin/env python3
"""Positive-allowlist AST guard for the RT-07 in-memory verifier."""
import ast
from pathlib import Path

ALLOWED_IMPORTS = {"base64", "binascii", "hashlib", "os", "types", "typing"}
ALLOWED_FROM_IMPORTS = {"types": {"MappingProxyType"}, "typing": {"NamedTuple"}}


def validate_source(source: str) -> None:
    tree = ast.parse(source)
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in ALLOWED_IMPORTS or alias.asname not in (None, alias.name):
                    raise AssertionError("disallowed import")
        elif isinstance(node, ast.ImportFrom):
            if node.level or node.module not in ALLOWED_FROM_IMPORTS:
                raise AssertionError("disallowed from-import")
            allowed_names = ALLOWED_FROM_IMPORTS[node.module]
            if any(alias.name not in allowed_names or alias.asname not in (None, alias.name) for alias in node.names):
                raise AssertionError("disallowed imported symbol or alias")

        if isinstance(node, ast.Name) and node.id == "os":
            parent = parents.get(node)
            if not (
                isinstance(parent, ast.Attribute)
                and parent.value is node
                and parent.attr == "environ"
                and not isinstance(parents.get(parent), ast.Attribute)
            ):
                raise AssertionError("os may be referenced only as os.environ")

        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "os":
            if node.attr != "environ":
                raise AssertionError("disallowed os attribute")

        if isinstance(node, ast.Name) and node.id == "__builtins__":
            raise AssertionError("dynamic builtins access is disallowed")

        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in {"getattr", "setattr", "delattr", "exec", "eval", "compile", "open", "__import__", "vars", "globals", "locals"}:
                raise AssertionError("dynamic or I/O call is disallowed")


def main() -> int:
    path = Path("scripts/p07/verify_rt07_secret_preflight.py")
    validate_source(path.read_text(encoding="utf-8"))
    print("RT-07 verifier AST boundary: PASS (stdlib allowlist; os.environ only)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
