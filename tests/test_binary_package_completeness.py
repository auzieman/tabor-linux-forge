import sys
from collections import UserDict
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from binary_package_completeness import package_set

class BinarySetTests(unittest.TestCase):
    declared = 'libexample deb libs optional arch=any\nlibexample-dev deb libdevel optional arch=any\nexample-data deb misc optional arch=all\nexample-x86 deb misc optional arch=amd64\n'
    def inspect(self, produced):
        return package_set(self.declared, produced, 'powerpcspe', lambda host, pattern: pattern in ('any', host))
    def test_runtime_alone_does_not_complete_source(self):
        r = self.inspect(['libexample'])
        self.assertFalse(r['complete'])
        self.assertEqual(r['missing'], ['example-data', 'libexample-dev'])
    def test_all_host_and_data_binaries_complete_source(self):
        self.assertTrue(self.inspect(['libexample', 'libexample-dev', 'example-data'])['complete'])
    def test_unknown_architecture_cannot_claim_completion(self):
        self.assertFalse(package_set('example deb libs optional', ['example'], 'powerpcspe', lambda *_: True)['complete'])
    def test_debian_parsed_package_list(self):
        parsed = [UserDict({'package': 'libexample-dev', 'package-type': 'deb',
                   'section': 'libdevel', 'priority': 'optional', '_other': 'arch=any'})]
        self.assertTrue(package_set(parsed, ['libexample-dev'], 'powerpcspe', lambda *_: True)['complete'])
        self.assertEqual(package_set(parsed, [], 'powerpcspe', lambda *_: True)['missing'], ['libexample-dev'])
    def test_empty_metadata_cannot_claim_completion(self):
        self.assertFalse(package_set('', ['example'], 'powerpcspe', lambda *_: True)['complete'])

class ProfileTests(unittest.TestCase):
    declared = 'runtime deb libs optional arch=any\ndesigner deb libdevel optional arch=any profile=!pkg.ui.noglade'
    def test_explicit_disabled_designer_is_recorded(self):
        r = package_set(self.declared, ['runtime'], 'powerpcspe', lambda *_: True,
                        active_profiles='cross,nocheck,pkg.ui.noglade')
        self.assertTrue(r['complete'])
        self.assertEqual(r['profile_excluded'], ['designer'])
    def test_designer_still_required_without_profile(self):
        self.assertFalse(package_set(self.declared, ['runtime'], 'powerpcspe', lambda *_: True,
                                     active_profiles='cross,nocheck')['complete'])
    def test_missing_runtime_is_not_hidden(self):
        self.assertFalse(package_set(self.declared, [], 'powerpcspe', lambda *_: True,
                                     active_profiles='pkg.ui.noglade')['complete'])
    def test_unknown_compound_profile_fails_closed(self):
        with self.assertRaises(ValueError):
            package_set('a deb libs optional arch=any profile=a+b', [], 'powerpcspe',
                        lambda *_: True, active_profiles='a')

if __name__ == '__main__': unittest.main()
