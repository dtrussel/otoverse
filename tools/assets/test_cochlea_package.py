"""The cochlea package's modules form layers: each imports only those before it. Run: npm run assets:test"""

import ast
import subprocess
import sys
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent / "cochlea"

# The layers, in order, as documented in generate_cochlea.py and docs/asset-pipeline.md.
LAYERS = ["params", "spiral", "canal", "meshing", "organ", "core", "capsule", "assemble", "array_params", "array"]


def sibling_imports(module: str) -> set[str]:
    """The package modules a module imports (``from .x import ...`` or ``from cochlea.x import ...``)."""
    tree = ast.parse((PACKAGE / f"{module}.py").read_text())
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            parts = (node.module or "").split(".")
            if node.level == 1 and node.module:  # from .x import ...
                found.add(parts[0])
            elif node.level == 1 or node.module == "cochlea":  # from . import x
                found.update(alias.name for alias in node.names)
            elif parts[0] == "cochlea":  # from cochlea.x import ...
                found.add(parts[1])
        elif isinstance(node, ast.Import):  # import cochlea.x
            found.update(a.name.split(".")[1] for a in node.names if a.name.startswith("cochlea."))
    return found


class LayeringTest(unittest.TestCase):
    def test_every_module_is_in_a_layer(self):
        modules = {f.stem for f in PACKAGE.glob("*.py")} - {"__init__"}
        self.assertEqual(modules, set(LAYERS))

    def test_modules_import_only_earlier_layers(self):
        """No module imports itself, a later one or an unknown one: the imports have no cycles."""
        for i, module in enumerate(LAYERS):
            with self.subTest(module=module):
                self.assertLessEqual(sibling_imports(module), set(LAYERS[:i]))

    def test_each_module_imports_on_its_own(self):
        tools = str(PACKAGE.parent)
        for module in LAYERS:
            with self.subTest(module=module):
                run = subprocess.run(
                    [sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, sys.argv[1]); import cochlea.{module}", tools],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    unittest.main()
