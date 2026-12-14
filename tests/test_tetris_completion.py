import ast
import json
import tempfile
import unittest
from pathlib import Path


class SourceCompletionTests(unittest.TestCase):
    def test_only_normal_target_build_completes_source(self):
        source = Path(__file__).resolve().parents[1] / 'tools/tetris.py'
        function = next(node for node in ast.parse(source.read_text()).body
                        if isinstance(node, ast.FunctionDef) and node.name == 'built_versions')
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            records = {
                'normal': {},
                'bootstrap': {'bootstrap': True},
                'debt': {'required_full_rebuild': True},
                'stage': {'build_profiles': 'cross,nocheck,stage1'},
                'root-only': {'build_root_only': True},
                'docs': {'binary_output_mode': 'indep-only'},
                'native': {'host_architecture': 'amd64'},
            }
            for name, overrides in records.items():
                record = dict(package=name, source_version='1', binary_nmu=0,
                              status='debian-packages-built-not-target-installed',
                              package_set={'complete': True}, **overrides)
                path = base / 'work' / name
                path.mkdir(parents=True)
                (path / 'receipt.json').write_text(json.dumps(record))
            namespace = {'BASE': base, 'json': json}
            exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), 'exec'), namespace)
            self.assertEqual(namespace['built_versions'](), {'normal': {('1', 0)}})


if __name__ == '__main__':
    unittest.main()
