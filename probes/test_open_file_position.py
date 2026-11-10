"""Clicking `path/to/file.ext:44` in a note opens that file at line 44, the path read from the note's folder or any folder above it."""
import os, sys, types, unittest

PACKAGES_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, PACKAGES_DIR)
for name in ("sublime", "sublime_plugin"):
    sys.modules.setdefault(name, types.ModuleType(name))
sublime = sys.modules["sublime"]
sublime.View, sublime.CLASS_LINE_START, sublime.CLASS_LINE_END, sublime.ENCODED_POSITION = object, 1, 2, 1
sublime.Region = getattr(sublime, "Region", None) or type("Region", (), {"__init__": lambda self, a, b: setattr(self, "a", a) or setattr(self, "b", b)})
sublime_plugin = sys.modules["sublime_plugin"]
sublime_plugin.TextCommand = sublime_plugin.ViewEventListener = object

import MarkdownEditing.open_url as open_url

PROJECT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "project")
NOTE = os.path.join(PROJECT, "notes", "triage.md")
TARGET = os.path.join(PROJECT, "test", "numbers", "sample.pairs.warp")


class FakeView:
    def __init__(self, text, cursor):
        self.text, self.cursor, self.opened = text, cursor, []

    def file_name(self):
        return NOTE

    def settings(self):
        return types.SimpleNamespace(get=lambda key, default=None: default)

    def window(self):
        return types.SimpleNamespace(open_file=lambda path, flags=0: self.opened.append((path, flags)))

    def size(self):
        return len(self.text)

    def sel(self):
        return [sublime.Region(self.cursor, self.cursor)]

    def substr(self, x):
        return self.text[x.a:x.b] if hasattr(x, "a") else self.text[x]

    def line(self, point):
        return sublime.Region(self.text.rfind("\n", 0, point) + 1, (self.text + "\n").find("\n", point))

    def classify(self, point):
        return (point == 0 or self.text[point - 1] == "\n") * 1 | (point == len(self.text) or self.text[point] == "\n") * 2


def opened_file(text, clicked_at):
    view = FakeView(text, text.index(clicked_at))
    command = open_url.OpenUrlCommand()
    command.view = view
    command.run(None)
    return view.opened


class OpenFilePositionTest(unittest.TestCase):
    def test_path_with_line_from_project_root(self):
        row = "| test/numbers/sample.pairs.warp:44 | \"real\" |"
        self.assertEqual(opened_file(row, "numbers"), [(TARGET + ":44", sublime.ENCODED_POSITION)])

    def test_click_on_line_number(self):
        self.assertEqual(opened_file("see test/numbers/sample.pairs.warp:44:3.", "44"), [(TARGET + ":44:3", sublime.ENCODED_POSITION)])

    def test_path_without_line(self):
        self.assertEqual(opened_file("see test/numbers/sample.pairs.warp here", "sample"), [(TARGET, 0)])


if __name__ == "__main__":
    unittest.main()
