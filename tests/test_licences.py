"""The licence list (REUSE.toml) and the shared checks in tools/: what they accept, and each problem they must report."""

import contextlib
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import check_licences  # noqa: E402
import check_shared  # noqa: E402

CODE = '[[annotations]]\npath = "**"\nSPDX-FileCopyrightText = "2026 Lab"\nSPDX-License-Identifier = "MIT"\n'


def part(path: str, licence: str, owner: str = "A. Maker") -> str:
    """One [[annotations]] part of a REUSE.toml, as text."""
    return f'[[annotations]]\npath = "{path}"\nSPDX-FileCopyrightText = "{owner}"\nSPDX-License-Identifier = "{licence}"\n'


class TemporaryFolder(unittest.TestCase):
    """A test with its own empty folder, `self.root`, removed afterwards."""

    def setUp(self) -> None:
        """Make the folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def write(self, files: dict[str, str]) -> None:
        """Write each text at its path below the folder, making the folders it needs."""
        for name, text in files.items():
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text(text, encoding="utf-8")


class LicenceTests(TemporaryFolder):
    """tools/check_licences.py on small projects."""

    def found(self, listing: str, *names: str, texts: tuple[str, ...] = ("MIT",)) -> list[str]:
        """The problems of a project with this REUSE.toml, these (empty) files and these licence texts."""
        files = {"LICENSE": "x", "code.py": "", "REUSE.toml": listing} | {f"LICENSES/{t}.txt": "x" for t in texts}
        self.write(files | {name: "" for name in names})
        return check_licences.problems(self.root)

    def test_this_repository_passes(self) -> None:
        """Every file here has an owner and a licence."""
        self.assertEqual(check_licences.problems(ROOT), [])

    def test_a_complete_list_passes(self) -> None:
        """Code under MIT and a picture with its own licence: nothing to report."""
        self.assertEqual(self.found(CODE + part("*.png", "CC-BY-4.0"), "a.png", texts=("MIT", "CC-BY-4.0")), [])

    def test_a_picture_with_the_licence_of_the_code_is_refused_unless_named(self) -> None:
        """A picture nobody thought of is reported; naming it says that its maker did choose that licence."""
        found = self.found(CODE, "a.png")
        self.assertEqual(len(found), 1)
        self.assertIn("a.png: has the licence of the code (MIT)", found[0])
        self.assertEqual(self.found(CODE + part("a.png", "MIT")), [])

    def test_a_file_that_no_part_fits_is_reported(self) -> None:
        """`*` stays in one folder, so a file further down has no answer."""
        self.assertEqual(self.found(part("*.py", "MIT"), "deep/b.py"), ["deep/b.py: no part of REUSE.toml fits it"])

    def test_a_missing_owner_is_reported(self) -> None:
        """An empty owner is not an answer."""
        self.assertIn("code.py: REUSE.toml gives no SPDX-FileCopyrightText", self.found(part("**", "MIT", owner="")))

    def test_an_unused_part_and_wrong_licence_texts_are_reported(self) -> None:
        """A part without files, a licence without its text and a text without files are each named."""
        found = "\n".join(self.found(CODE + part("gone.py", "OFL-1.1"), texts=("MIT", "CC-BY-4.0")))
        self.assertIn("REUSE.toml: no file fits gone.py", found)
        self.assertIn("LICENSES/OFL-1.1.txt: missing", found)
        self.assertIn("LICENSES/CC-BY-4.0.txt: no file has this licence", found)

    def test_a_list_that_cannot_be_used_is_reported(self) -> None:
        """A missing, broken or empty list, and a part without a path, each give one clear message."""
        self.assertIn("missing", check_licences.problems(self.root)[0])
        for listing, message in (("[[", "cannot be read"), ("version = 1", "no [[annotations]]"), ("[[annotations]]\nx = 1", "no path")):
            with self.subTest(listing=listing):
                found = self.found(listing)
                self.assertEqual(len(found), 1)
                self.assertIn(message, found[0])

    def test_a_file_to_ask_about_first_is_listed_but_passes(self) -> None:
        """An undecided licence is no problem, and is still named."""
        self.assertEqual(self.found(CODE + part("a.png", check_licences.UNKNOWN), "a.png", texts=("MIT", check_licences.UNKNOWN)), [])
        self.assertEqual(check_licences.unknown_files(self.root), ["a.png"])

    def test_git_projects_see_accents_and_skip_ignored_files(self) -> None:
        """A name with letters such as "ä" is checked; a file that Git ignores is not."""
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        found = self.found(CODE, "Jääkäri.png", "built.png", ".gitignore")
        self.assertEqual(len(found), 2)
        self.write({".gitignore": "built.png\n"})
        found = check_licences.problems(self.root)
        self.assertEqual(len(found), 1)
        self.assertIn("Jääkäri.png", found[0])

    def test_main_fails_only_for_a_problem(self) -> None:
        """The exit code is what stops the build."""
        with contextlib.redirect_stdout(io.StringIO()):
            self.found(CODE)
            self.assertEqual(check_licences.main(self.root), 0)
            self.write({"a.png": ""})
            self.assertEqual(check_licences.main(self.root), 1)


class SharedTests(TemporaryFolder):
    """tools/check_shared.py: a shared file that was changed or lost here is reported."""

    def record(self) -> None:
        """Write one shared file and the record of its fingerprint."""
        code = hashlib.sha256(b"one\ntwo\n").hexdigest()
        self.write({"a.py": "one\ntwo\n", check_shared.RECORD: json.dumps({"version": 1, "files": {"a.py": code}})})

    def test_unchanged_files_pass_whatever_ends_their_lines(self) -> None:
        """The files of this repository pass, and so does a copy with Windows line ends."""
        self.assertEqual(check_shared.problems(), [])
        self.record()
        (self.root / "a.py").write_bytes(b"one\r\ntwo\r\n")
        self.assertEqual(check_shared.problems(self.root), [])

    def test_a_changed_or_missing_file_is_reported(self) -> None:
        """Each is named, and stops the build."""
        self.record()
        self.write({"a.py": "other\n"})
        self.assertIn("a.py: changed here", check_shared.problems(self.root)[0])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_shared.main(self.root), 1)
        (self.root / "a.py").unlink()
        self.assertIn("a.py: missing", check_shared.problems(self.root)[0])

    def test_a_missing_or_damaged_record_is_reported(self) -> None:
        """Without a usable record nothing can be compared, so that is a problem too."""
        self.assertIn("missing", check_shared.problems(self.root)[0])
        for text in ("{", "{}", '{"version": "x", "files": {}}'):
            with self.subTest(text=text):
                self.write({check_shared.RECORD: text})
                self.assertIn("damaged", check_shared.problems(self.root)[0])


if __name__ == "__main__":
    unittest.main()
