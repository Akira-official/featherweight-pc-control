"""python -m unittest test_pilot   The safety limits, and how screen lines are listed. No screen, model or GPU needed."""
import unittest
from types import SimpleNamespace as NS
import numpy as np
from pilot import Pilot, Refused, check, listing
from screenvision.reader import Line

def ok(act, words="", app="chrome.exe", typed=""):
    try: check(act, words, app, typed); return True
    except Refused: return False

class Limits(unittest.TestCase):
    def test_keys(self):
        for k in ("ctrl+t", "enter", "Ctrl + L", "win"): self.assertTrue(ok({"a": "press", "keys": k}), k)
        for k in ("win+r", "alt+f4", "delete", "ctrl+w", "win+x", "ctrl+shift+delete"): self.assertFalse(ok({"a": "press", "keys": k}), k)
    def test_programs(self):
        self.assertFalse(ok({"a": "type", "text": "hi"}, app="discord.exe"))
        self.assertFalse(ok({"a": "click", "n": 1}, "Reply", app="claude.exe"))
        self.assertTrue(ok({"a": "press", "keys": "win"}, app="discord.exe"))
    def test_start_menu(self):
        e = "searchhost.exe"
        self.assertTrue(ok({"a": "type", "text": "Google Chrome"}, app=e)); self.assertTrue(ok({"a": "type", "text": "chrome"}, app=e))
        self.assertFalse(ok({"a": "type", "text": "cmd"}, app=e))
        self.assertTrue(ok({"a": "press", "keys": "enter"}, app=e, typed="chrome")); self.assertFalse(ok({"a": "press", "keys": "enter"}, app=e))
        self.assertTrue(ok({"a": "click", "n": 1}, "Google Chrome", e)); self.assertFalse(ok({"a": "click", "n": 1}, "Recycle Bin", e))
    def test_buttons(self):
        for w in ("Subscribe", "Buy now", "Sign in", "Delete"): self.assertFalse(ok({"a": "click", "n": 1}, w), w)
        self.assertTrue(ok({"a": "click", "n": 1}, "Numb (Official Music Video)")); self.assertTrue(ok({"a": "click", "n": 1}, "Post Malone - Circles")); self.assertFalse(ok({"a": "click", "n": 1}, "Post"))
        self.assertTrue(ok({"a": "click", "n": 1}, "Why you should never share your code with anyone at all"))

class ClickTarget(unittest.TestCase):
    def pilot(self, under):
        self.clicks = []
        hands = NS(front_app=lambda: "chrome.exe", app_at=lambda x, y: under, stop_wanted=lambda: False, click=lambda x, y: self.clicks.append((x, y)))
        return Pilot("", NS(frame=np.zeros((100, 200, 4))), hands, None, "", None)
    def test_click_lands_in_other_program(self):
        shown = [Line((10, 10, 50, 20), "+ New", 1.0)]
        for act in ({"a": "click", "n": 1}, {"a": "click_at", "x": 90, "y": 90}):
            with self.assertRaises(Refused): self.pilot("claude.exe").perform(act, shown)
            self.assertEqual(self.clicks, [])
            self.pilot("chrome.exe").perform(act, shown); self.assertEqual(len(self.clicks), 1)

class Listing(unittest.TestCase):
    def test_numbers_match(self):
        ls = [Line((10, y, 110, y + 10), f"line {y}", 1.0) for y in range(0, 2000, 20)]
        shown, text = listing(ls, 30)
        self.assertEqual(len(shown), 30); self.assertEqual(text.splitlines()[4].split("|"), ["5", "60,85", "line 80"]); self.assertEqual(shown[4].text, "line 80")

if __name__ == "__main__": unittest.main()
