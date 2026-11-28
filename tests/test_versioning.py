import unittest
from _test_loader import ensure_package_loaded
ensure_package_loaded()

from update_checker_pkg.versioning import compare_versions, is_newer, stable_release_tag


class VersioningTests(unittest.TestCase):
    def test_stable_and_prerelease_validation(self):
        self.assertEqual(stable_release_tag(" v25.09.2 "), "25.09.2")
        for value in ("25.09rc1", "25.09.2-beta.1", "latest123", "25.09+build.7"):
            self.assertIsNone(stable_release_tag(value))

    def test_final_is_newer_than_prerelease(self):
        self.assertTrue(is_newer("25.09", "25.09rc1"))
        self.assertTrue(is_newer("25.09rc2", "25.09-beta.9"))
        self.assertTrue(is_newer("25.09", "25.09.0-rc.4"))

    def test_fork_metadata_does_not_count_as_a_version_component(self):
        self.assertEqual(compare_versions("26.09.4", "26.09.4+fsrs7.build.115"), 0)
        self.assertTrue(is_newer("26.09.5", "26.09.4+fsrs7.build.115"))

    def test_compare_dynamic_padding(self):
        self.assertEqual(compare_versions("25.09", "25.09.0"), 0)
        self.assertEqual(compare_versions("25.10", "25.9.9"), 1)
        self.assertEqual(compare_versions("25.09.1", "25.09.2"), -1)

    def test_is_newer(self):
        self.assertTrue(is_newer("25.09.2", "25.07.5"))
        self.assertFalse(is_newer("25.07.5", "25.07.5"))


if __name__ == "__main__":
    unittest.main()
