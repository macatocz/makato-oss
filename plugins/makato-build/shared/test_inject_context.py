"""Unit + integration tests for the context-bundle resolver.

Run from repo root:
    python3 -m unittest discover plugins/makato-build/shared -p 'test_*.py'

Stdlib only (mirrors `parse-sarif.py --selftest` precedent). PyYAML is required
for the integration test because the production config is YAML — the integration
test will be skipped if PyYAML is unavailable.
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

# Allow `from inject_context import …` whether discovery is run from the repo
# root or from the shared/ directory itself. unittest's discovery uses the
# discovery path's parent as sys.path[0], so we also add the directory holding
# this file.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from inject_context import (  # noqa: E402  (sys.path mutation above)
    BundleResolutionError,
    resolve_bundles,
    resolve_context_paths,
)

# A canonical in-memory config used by every unit case so the tests do not
# couple to the production YAML file. Bundles are intentionally listed in an
# order that is NOT specificity-sorted so the resolver must do the sort itself.
_CONFIG = {
    "version": "1.0",
    "bundles": [
        {
            "name": "default",
            "globs": ["**/*"],
            "rules": ["rules/default.md", "rules/shared.md"],
        },
        {
            "name": "python",
            "globs": ["**/*.py", "**/*.pyi"],
            "rules": ["rules/python.md", "rules/shared.md"],
        },
        {
            "name": "typescript",
            "globs": ["**/*.ts", "**/*.tsx"],
            "rules": ["rules/typescript.md", "rules/shared.md"],
        },
        {
            "name": "sql",
            "globs": ["**/*.sql", "**/migrations/**"],
            "rules": ["rules/sql.md"],
        },
    ],
}


class SingleMatchTests(unittest.TestCase):
    """Case 1 — Single matching glob → that bundle's rules + default appended."""

    def test_single_python_file_yields_python_then_default(self) -> None:
        rules, warning = resolve_bundles(["src/main.py"], _CONFIG)

        # python's rules first, default's rules last, dedup applied on
        # `rules/shared.md` which appears in both.
        self.assertEqual(
            rules,
            ["rules/python.md", "rules/shared.md", "rules/default.md"],
        )
        self.assertIsNone(warning)


class MultiMatchAndDedupTests(unittest.TestCase):
    """Case 2 — Multi-match → declaration/specificity order + dedup-first."""

    def test_python_and_typescript_both_appear_default_last_and_no_duplicates(
        self,
    ) -> None:
        rules, warning = resolve_bundles(["src/foo.ts", "src/bar.py"], _CONFIG)

        # Order is governed by specificity (descending), then by declaration
        # order at the same specificity tier. `default` is always last.
        # `rules/shared.md` is in python, typescript, and default — dedup must
        # keep the first occurrence only.
        self.assertIn("rules/python.md", rules)
        self.assertIn("rules/typescript.md", rules)
        self.assertEqual(rules.count("rules/shared.md"), 1)
        # default rules MUST be last (after both python and typescript)
        self.assertEqual(rules[-1], "rules/default.md")
        py_idx = rules.index("rules/python.md")
        ts_idx = rules.index("rules/typescript.md")
        default_idx = rules.index("rules/default.md")
        self.assertLess(py_idx, default_idx)
        self.assertLess(ts_idx, default_idx)
        self.assertIsNone(warning)


class SpecificityTests(unittest.TestCase):
    """Case 3 — More-specific glob wins over a less-specific one."""

    def test_python_beats_default_for_a_py_file(self) -> None:
        # Both python (**/*.py) and default (**/*) match foo.py. The resolver
        # MUST sort by glob specificity — measured as literal-segment count
        # (higher = more specific) — so python's rules precede default's.
        rules, warning = resolve_bundles(["foo.py"], _CONFIG)

        self.assertLess(
            rules.index("rules/python.md"),
            rules.index("rules/default.md"),
            "python rules must precede default rules for a .py file",
        )
        self.assertIsNone(warning)

    def test_sql_migrations_path_matches_sql_bundle(self) -> None:
        # `migrations/001_init.sql` matches both `**/*.sql` and
        # `**/migrations/**`. Both belong to the same bundle, so dedup is
        # within-bundle — sql's rule list must appear once.
        rules, warning = resolve_bundles(["migrations/001_init.sql"], _CONFIG)

        self.assertIn("rules/sql.md", rules)
        self.assertEqual(rules.count("rules/sql.md"), 1)
        self.assertIsNone(warning)


class EmptyInputTests(unittest.TestCase):
    """Case 4 — Empty changed_files → default-only output, no warning."""

    def test_empty_list_returns_default_rules_only(self) -> None:
        rules, warning = resolve_bundles([], _CONFIG)

        self.assertEqual(rules, ["rules/default.md", "rules/shared.md"])
        self.assertIsNone(
            warning,
            "empty input is a valid 'no work to scope' case, not a warning",
        )


class NoMatchWarningTests(unittest.TestCase):
    """Case 5 — File doesn't match any non-default bundle → fallback + warn."""

    def test_unmatched_extension_falls_back_to_default_with_warning(self) -> None:
        # Build a config WITHOUT the catch-all `**/*` default so we can show a
        # file that truly matches nothing except after the fallback.
        config_strict = {
            "version": "1.0",
            "bundles": [
                {
                    "name": "default",
                    "globs": ["**/never-matches-anything-real"],
                    "rules": ["rules/default.md"],
                },
                {
                    "name": "python",
                    "globs": ["**/*.py"],
                    "rules": ["rules/python.md"],
                },
            ],
        }
        rules, warning = resolve_bundles(["README.md"], config_strict)

        self.assertEqual(rules, ["rules/default.md"])
        self.assertIsNotNone(warning, "no-match path must emit a warning")
        assert warning is not None  # narrow for the next assertions
        self.assertEqual(warning["code"], "no-match-fallback")
        self.assertIn("README.md", warning["unmatched_files"])


class MissingDefaultTests(unittest.TestCase):
    """Case 6 — Config has no `default` bundle → HALT-006."""

    def test_missing_default_raises_bundle_resolution_error_with_halt_code(
        self,
    ) -> None:
        config_no_default = {
            "version": "1.0",
            "bundles": [
                {
                    "name": "python",
                    "globs": ["**/*.py"],
                    "rules": ["rules/python.md"],
                },
            ],
        }

        with self.assertRaises(BundleResolutionError) as cm:
            resolve_bundles(["foo.py"], config_no_default)

        self.assertEqual(cm.exception.halt_code, "HALT-006")
        self.assertIn("default", str(cm.exception).lower())


class SchemaValidationTests(unittest.TestCase):
    """Bundle-schema guards surfaced by the diff-reviewer (C-1, C-2)."""

    def test_duplicate_bundle_name_raises_with_halt_code(self) -> None:
        # Two bundles named `python` would silently alias in a name→bundle
        # dict, causing the first definition's rules to be lost. The resolver
        # must reject this rather than emit a confusing rule list.
        config_dup = {
            "version": "1.0",
            "bundles": [
                {"name": "python", "globs": ["**/*.py"], "rules": ["rules/A.md"]},
                {"name": "python", "globs": ["**/*.py"], "rules": ["rules/B.md"]},
                {"name": "default", "globs": ["**/*"], "rules": ["rules/d.md"]},
            ],
        }

        with self.assertRaises(BundleResolutionError) as cm:
            resolve_bundles(["foo.py"], config_dup)

        self.assertEqual(cm.exception.halt_code, "HALT-006")
        self.assertIn("python", str(cm.exception))

    def test_bundle_missing_name_raises_with_halt_code(self) -> None:
        # A bundle entry without a `name` field used to raise a bare KeyError
        # — opaque for callers that only catch BundleResolutionError.
        config_no_name = {
            "version": "1.0",
            "bundles": [
                {"globs": ["**/*.py"], "rules": ["rules/X.md"]},
                {"name": "default", "globs": ["**/*"], "rules": ["rules/d.md"]},
            ],
        }

        with self.assertRaises(BundleResolutionError) as cm:
            resolve_bundles(["foo.py"], config_no_name)

        self.assertEqual(cm.exception.halt_code, "HALT-006")
        self.assertIn("name", str(cm.exception).lower())

    def test_bundle_with_empty_globs_is_silently_inert(self) -> None:
        # A bundle declared with `globs: []` must not crash and must not match
        # any file. Functionally equivalent to omitting the bundle entirely.
        config_empty_globs = {
            "version": "1.0",
            "bundles": [
                {"name": "inert", "globs": [], "rules": ["rules/never.md"]},
                {"name": "default", "globs": ["**/*"], "rules": ["rules/d.md"]},
            ],
        }

        rules, warning = resolve_bundles(["foo.py"], config_empty_globs)

        self.assertNotIn("rules/never.md", rules)
        self.assertEqual(rules, ["rules/d.md"])
        self.assertIsNone(warning)


class RepositoryContextTests(unittest.TestCase):
    """Selected-repo routing retains rules without specs and rejects scope leaks."""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.context = self.root / "context" / "consumer"
        self.context.mkdir(parents=True)

    def test_bundle_rules_survive_missing_and_empty_index(self) -> None:
        golden = self.context / "harness" / "golden-rules.md"
        golden.parent.mkdir()
        golden.write_text("Never bypass approval.", encoding="utf-8")
        for index in (None, {}, {"entries": []}):
            with self.subTest(index=index):
                paths = resolve_context_paths(self.root, "consumer", ["context/{repo}/harness/golden-rules.md"], index)
                self.assertEqual(paths, ["context/consumer/harness/golden-rules.md"])
                self.assertEqual((self.root / paths[0]).read_text(encoding="utf-8"), "Never bypass approval.")

    def test_nested_index_selects_keywords_and_unmatched_mandatory_rules(self) -> None:
        index = {
            "repo": "consumer",
            "entries": [
                {"path": "standards/python.md", "keywords": ["python"]},
                {"path": "standards/sql.md", "keywords": ["sql"]},
                {"path": "harness/golden-rules.md"},
                {"path": "decisions/approval.md", "always": True},
            ],
        }
        paths = resolve_context_paths(self.root, "consumer", [], index, ["PYTHON"])
        self.assertEqual(paths, ["context/consumer/standards/python.md", "context/consumer/harness/golden-rules.md", "context/consumer/decisions/approval.md"])

    def test_bundle_index_and_absolute_paths_are_deduplicated_after_aliases(self) -> None:
        index = {
            "repo": "consumer",
            "rule_aliases": {"codebase/patterns.md": "standards/patterns.md"},
            "entries": [{"path": "standards/./patterns.md", "always": True}],
        }
        rules = ["context/{repo}/codebase/patterns.md", str(self.context / "standards" / "patterns.md")]
        self.assertEqual(resolve_context_paths(self.root, "consumer", rules, index), ["context/consumer/standards/patterns.md"])

    def test_mandatory_rule_is_not_cut_off_after_eight_optional_paths(self) -> None:
        rules = [f"rules/optional-{i}.md" for i in range(9)]
        index = {"entries": [{"path": "harness/golden-rules.md"}]}
        self.assertIn("context/consumer/harness/golden-rules.md", resolve_context_paths(self.root, "consumer", rules, index))

    def test_wrong_repository_index_halts_instead_of_falling_back(self) -> None:
        with self.assertRaises(BundleResolutionError) as caught:
            resolve_context_paths(self.root, "consumer", [], {"repo": "other", "entries": []})
        self.assertEqual(caught.exception.halt_code, "HALT-006")

    def test_escaping_index_bundle_and_alias_paths_are_rejected(self) -> None:
        cases = [
            (["context/other/harness/golden-rules.md"], None),
            ([str(self.root.parent / "private.md")], None),
            ([], {"entries": [{"path": "../other/rules.md", "always": True}]}),
            (["context/{repo}/codebase/patterns.md"], {"rule_aliases": {"codebase/patterns.md": "../../../private.md"}}),
        ]
        for rules, index in cases:
            with self.subTest(rules=rules, index=index):
                with self.assertRaises(BundleResolutionError) as caught:
                    resolve_context_paths(self.root, "consumer", rules, index)
                self.assertEqual(caught.exception.halt_code, "HALT-006")

    def test_symlink_cannot_import_another_repository_rules(self) -> None:
        other = self.root / "context" / "other"
        other.mkdir()
        (other / "rules.md").write_text("Other repo only.", encoding="utf-8")
        (self.context / "rules.md").symlink_to(other / "rules.md")
        with self.assertRaises(BundleResolutionError) as caught:
            resolve_context_paths(self.root, "consumer", ["context/{repo}/rules.md"])
        self.assertEqual(caught.exception.halt_code, "HALT-006")

    def test_aliases_are_local_to_the_supplied_repository_index(self) -> None:
        rules = ["context/{repo}/codebase/patterns.md"]
        self.assertEqual(resolve_context_paths(self.root, "other", rules), ["context/other/codebase/patterns.md"])

    def test_legacy_file_entry_with_null_optional_metadata_preserves_hard_rule(self) -> None:
        index = {"entries": [{"file": "policy.md", "always": True, "keywords": None, "title": None}]}
        self.assertEqual(resolve_context_paths(self.root, "consumer", [], index), ["context/consumer/policy.md"])

    def test_malformed_index_collections_halt_instead_of_dropping_rules(self) -> None:
        for index in ({"rule_aliases": {"policy.md": None}}, {"entries": ["policy.md"]}):
            with self.subTest(index=index):
                with self.assertRaises(BundleResolutionError) as caught:
                    resolve_context_paths(self.root, "consumer", [], index)
                self.assertEqual(caught.exception.halt_code, "HALT-006")

    def test_repository_identity_cannot_escape_the_selected_context(self) -> None:
        for name in ("", ".", "..", "../other", "other/repo", "other\\repo"):
            with self.subTest(name=name):
                with self.assertRaises(BundleResolutionError) as caught:
                    resolve_context_paths(self.root, name, [])
                self.assertEqual(caught.exception.halt_code, "HALT-006")

    def test_explicit_index_paths_may_reference_docs_in_the_same_repository(self) -> None:
        index = {"entries": [{"path": "../../docs/policy.md", "always": True}]}
        self.assertEqual(resolve_context_paths(self.root, "consumer", [], index), ["docs/policy.md"])


class IntegrationTests(unittest.TestCase):
    """Loads the real context-bundles.yml and exercises the resolver."""

    @classmethod
    def setUpClass(cls) -> None:
        try:
            import yaml  # noqa: F401
        except ImportError:  # pragma: no cover - skip when PyYAML absent
            raise unittest.SkipTest("PyYAML not installed")

        # repo_root = three levels up from this file:
        #   plugins/makato-build/shared/test_inject_context.py
        cls.repo_root = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))
        cls.config_path = os.path.join(
            cls.repo_root,
            "plugins",
            "makato-build",
            "config",
            "context-bundles.yml",
        )
        if not os.path.exists(cls.config_path):
            raise unittest.SkipTest(f"production config not found at {cls.config_path}")

    def _load(self) -> dict:
        import yaml

        with open(self.config_path, encoding="utf-8") as fh:
            return yaml.safe_load(fh)

    def test_production_yaml_declares_canonical_bundles(self) -> None:
        data = self._load()

        names = {b["name"] for b in data["bundles"]}
        self.assertGreaterEqual(len(data["bundles"]), 4, "must define at least 4 bundles")
        self.assertEqual(
            names & {"typescript", "python", "sql", "default"},
            {"typescript", "python", "sql", "default"},
            "all four canonical bundles must be present",
        )
        # Schema sanity per bundle.
        for bundle in data["bundles"]:
            self.assertIn("name", bundle)
            self.assertIn("globs", bundle)
            self.assertIn("rules", bundle)
            self.assertIsInstance(bundle["globs"], list)
            self.assertIsInstance(bundle["rules"], list)
            self.assertGreater(len(bundle["globs"]), 0)

    def test_resolver_against_real_config_with_mixed_workload(self) -> None:
        config = self._load()
        changed = [
            "src/foo.ts",
            "src/bar.py",
            "migrations/001_init.sql",
            "README.md",
        ]
        rules, warning = resolve_bundles(changed, config)

        # No warning — every file matches something (default glob is `**/*`).
        self.assertIsNone(warning)

        # All three tech-specific bundles AND default must appear.
        joined = "\n".join(rules)
        self.assertIn("standards/typescript.md", joined)
        self.assertIn("standards/python.md", joined)
        self.assertIn("standards/sql.md", joined)

        # Default rules must be at the end of the list. Resolve the actual
        # default-bundle rule paths from the parsed config rather than hard-
        # coding substrings — keeps this assertion robust when the production
        # config renames or reorders default rules.
        default_bundle = next(b for b in config["bundles"] if b["name"] == "default")
        default_rule_set = set(default_bundle["rules"])
        # Every default rule that survived dedup must appear in the output.
        default_indices = [i for i, r in enumerate(rules) if r in default_rule_set]
        self.assertGreater(len(default_indices), 0, "default rules must appear in output")
        last_default_index = max(default_indices)
        non_default_indices = [i for i, r in enumerate(rules) if r not in default_rule_set]
        self.assertTrue(
            all(i < last_default_index for i in non_default_indices),
            "default rules must be after all bundle-specific rules",
        )

        # Dedup: every path appears exactly once.
        self.assertEqual(len(rules), len(set(rules)), "no duplicate rule paths")

    def test_makato_python_route_uses_existing_files_without_changing_other_repos(self) -> None:
        import yaml

        root = Path(self.repo_root)
        with (root / "context" / "makato-oss" / "index.yml").open(encoding="utf-8") as fh:
            index = yaml.safe_load(fh)
        rules, _ = resolve_bundles(["plugins/example/shared/helper.py"], self._load())
        paths = resolve_context_paths(root, "makato-oss", rules, index, ["python"])
        self.assertIn("context/makato-oss/standards/patterns.md", paths)
        self.assertIn("context/makato-oss/harness/golden-rules.md", paths)
        for path in paths:
            self.assertTrue((root / path).is_file(), path)
        self.assertEqual(paths.count("context/makato-oss/standards/python.md"), 1)
        other_paths = resolve_context_paths(root, "other", rules)
        self.assertIn("context/other/codebase/patterns.md", other_paths)
        self.assertNotIn("context/other/standards/patterns.md", other_paths)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
