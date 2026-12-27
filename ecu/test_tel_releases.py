#!/usr/bin/env python3
"""tel_releases.json against the recipes: each release of a `...-tel6`,
`...-tel7`, `...-tel8` or `...-tel9` image (the byte 0x6B2 carries in b1; README, *The idle's
four bytes saved*) maps to one recipe of that release, the commit its image was
built at and the image's SHA-256, and every recipe with a release has
its entry. **A release whose recipe was built anew under the same name
stays, with `superseded_by`** — the release that took its place (release
1, written 20/12/2026: its status silent): the recipe then carries the
last of the chain, and the superseded image is the recipe's at that
entry's own commit. The SHA-256 itself is checked by building the image
from the owner's original (`m59img.py shaped`), which the repository
never holds.

From 23/12/2026 (*the owner*) the number goes up only when the last one is
in the car: an image not yet written is built anew under its own number and
its entry written over, so no `superseded_by` comes of it any more.

Standard library only."""
import json
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59img  # noqa: E402

PATH = os.path.join(HERE, "tel_releases.json")


class Releases(unittest.TestCase):
    def setUp(self):
        with open(PATH, encoding="utf-8") as f:
            self.releases = json.load(f)

    def test_every_entry_is_whole_and_its_recipe_carries_it(self):
        self.assertTrue(self.releases)
        for key, entry in self.releases.items():
            with self.subTest(release=key):
                self.assertRegex(key, r"^[1-9][0-9]{0,2}$")
                release = int(key)
                self.assertLessEqual(release, 255)
                self.assertEqual(set(entry) - {"superseded_by"},
                                 {"recipe", "commit", "sha256", "built", "why"})
                self.assertRegex(entry["commit"], r"^[0-9a-f]{7,40}$")
                self.assertRegex(entry["sha256"], r"^[0-9a-f]{64}$")
                self.assertRegex(entry["built"], r"^\d{1,2}/\d{1,2}/\d{4}$")
                recipe = m59img.RECIPES.get(entry["recipe"])
                self.assertIsNotNone(recipe, entry["recipe"])
                # `...-tel7`: a `...-tel6` image with the front probe's
                # frame, the release its status sends counted on;
                # `...-tel8`: that one trimming the idle's four itself
                # (tools/ecuframe.py knows a trimming release by this ending)
                # `...-tel9`: the frames made anew and the tuning over CAN,
                # the trim as `...-tel8`'s
                self.assertEqual(entry["recipe"].endswith(("-tel7", "-tel8", "-tel9")),
                                 bool(recipe.get("probe")))
                self.assertEqual(entry["recipe"].endswith(("-tel8", "-tel9")),
                                 recipe.get("trim") is not None)
                self.assertEqual(entry["recipe"].endswith("-tel9"), bool(recipe.get("tune")))
                self.assertTrue(entry["recipe"].endswith(("-tel6", "-tel7", "-tel8", "-tel9")))
                if "superseded_by" in entry:
                    # the same recipe built anew: a later release, in the manifest
                    later = entry["superseded_by"]
                    self.assertIsInstance(later, int)
                    self.assertGreater(later, release)
                    self.assertIn(str(later), self.releases)
                    self.assertEqual(self.releases[str(later)]["recipe"], entry["recipe"])
                else:
                    self.assertEqual(recipe.get("fuelsave"), release)

    def test_every_entrys_commit_holds_its_recipe_at_that_release(self):
        """The audit's S02.1: the registry of release 6's own commit still
        named its parent, whose recipes ended at release 5. The commit that
        builds an image cannot name itself; the next one puts it right, and
        this holds it, where the clone has the history (CI's has not)."""
        def shown(commit, name):
            r = subprocess.run(["git", "-C", HERE, "show", f"{commit}:ecu/{name}"],
                               capture_output=True, encoding="utf-8")
            return json.loads(r.stdout) if r.returncode == 0 else {}
        try:
            seen = {k: [shown(e["commit"], f"{x}_recipes.json").get(e["recipe"])
                        for x in ("cyl", "spark", "tune")]
                    for k, e in self.releases.items()
                    if subprocess.run(["git", "-C", HERE, "cat-file", "-e", e["commit"] + "^{commit}"],
                                      capture_output=True).returncode == 0}
        except OSError:
            seen = {}
        if len(seen) < len(self.releases) - 1:       # the newest may still name none
            self.skipTest("no history in this clone")
        for k, entries in seen.items():
            with self.subTest(release=k):
                self.assertIn(int(k), [r.get("save", r.get("release")) for r in entries if r])

    def test_every_recipe_with_a_release_has_its_entry_and_none_twice(self):
        saved = {name: r["fuelsave"] for name, r in m59img.RECIPES.items()
                 if r.get("fuelsave") is not None}
        self.assertEqual({int(k): e["recipe"] for k, e in self.releases.items()
                          if "superseded_by" not in e},
                         {v: k for k, v in saved.items()})
        hashes = [e["sha256"] for e in self.releases.values()]
        self.assertEqual(len(hashes), len(set(hashes)))

    def test_the_readme_names_each_release_and_its_hash(self):
        with open(os.path.join(HERE, "README.md"), encoding="utf-8") as f:
            readme = f.read()
        for key, entry in self.releases.items():
            with self.subTest(release=key):
                self.assertIn(entry["sha256"], readme)
                self.assertIn(entry["recipe"], readme)
                self.assertTrue(re.search(rf"release {key}\b", readme))

    def test_the_release_notes_have_each_release(self):
        """changelog.md: a row of *Versions* and a section for every
        release, its SHA-256's first eight digits in the row."""
        with open(os.path.join(HERE, "changelog.md"), encoding="utf-8") as f:
            notes = f.read()
        table, _, sections = notes.partition("## Next — not cut yet")
        self.assertTrue(sections)
        for key, entry in self.releases.items():
            with self.subTest(release=key):
                row = [line for line in table.splitlines()
                       if re.match(rf"\| \**{key}\** \|", line)]
                self.assertEqual(len(row), 1)
                self.assertIn(entry["sha256"][:8], row[0])
                self.assertEqual(sections.count(f"\n## Release {key} — "), 1)


if __name__ == "__main__":
    unittest.main()
