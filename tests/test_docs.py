"""Catches the most common ways documentation goes stale."""
import re
import tempfile
import unittest
from pathlib import Path

from agent.command_handler import CommandHandler
from tools.filesystem import FileSystem
from tools.terminal import Terminal

ROOT = Path(__file__).resolve().parent.parent


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


class DocumentationTests(unittest.TestCase):
    def test_links_point_to_existing_files(self):
        for doc in [*ROOT.glob("*.md"), *ROOT.glob("docs/**/*.md")]:
            for target in re.findall(r"\]\(([^)#]+\.md)\)", doc.read_text(encoding="utf-8")):
                with self.subTest(doc=doc.name, target=target):
                    self.assertTrue((doc.parent / target).is_file())

    def test_source_files_appear_in_architecture(self):
        architecture = read("docs/architecture.md")
        sources = [ROOT / "main.py", *ROOT.glob("agent/*.py"), *ROOT.glob("tools/*.py")]
        for source in sources:
            name = source.relative_to(ROOT).as_posix()
            with self.subTest(name):
                self.assertIn(f"`{name}`", architecture)

    def test_every_command_is_documented(self):
        doc = read("docs/modules/command-handler.md")
        with tempfile.TemporaryDirectory() as temp:
            filesystem = FileSystem(Path(temp))
            terminal = Terminal(filesystem.root, confirm=lambda request: False)
            help_text = CommandHandler(filesystem, terminal).handle("help").output
        for line in help_text.splitlines():
            usage = line.split("  ")[0]
            with self.subTest(usage):
                self.assertIn(f"`{usage}`", doc)


if __name__ == "__main__":
    unittest.main()
