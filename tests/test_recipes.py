import contextlib
import io
import runpy
import unittest


class Recipes(unittest.TestCase):
    def test_offline_recipes(self):
        names = "heatmap hud ranking idle_gate tune quiet_layout tiny_signal colors line_items letter_sort candidates path_preview"
        for name in names.split():
            with self.subTest(name=name), contextlib.redirect_stdout(io.StringIO()):
                runpy.run_module("recipes." + name, run_name="__main__")
