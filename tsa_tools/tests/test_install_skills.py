from pathlib import Path
import tempfile
import unittest

from tsa_tools.install_skills import (
    ROOT,
    NAMES,
    ROOT_PAYLOADS,
    InstallError,
    check_sources,
    install,
    verify,
)


class InstallSkillsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.project = Path(self.temp.name).resolve()
        self.dest = self.project / ".github" / "skills"

    def tearDown(self):
        self.temp.cleanup()

    def test_source_inventory_and_entry_links(self):
        self.assertEqual(set(check_sources(ROOT)), set(NAMES + ROOT_PAYLOADS))

    def test_full_payload_install_and_verify(self):
        other = self.dest / "scene-production"
        other.mkdir(parents=True)
        (other / "SKILL.md").write_text("unrelated", encoding="utf-8")
        result = install(ROOT, self.project)
        self.assertEqual(result, verify(ROOT, self.project))
        self.assertEqual(result["native_discovery"], "NOT_TESTED")
        self.assertEqual((other / "SKILL.md").read_text(encoding="utf-8"), "unrelated")
        for name in ROOT_PAYLOADS:
            self.assertTrue((self.project / name).is_dir())
        self.assertEqual(install(ROOT, self.project), result)

    def test_existing_identical_root_payloads_are_preserved(self):
        import shutil

        for name in ROOT_PAYLOADS:
            shutil.copytree(ROOT / name, self.project / name)
        before = {
            name: check_sources(ROOT)[name]
            for name in ROOT_PAYLOADS
        }
        result = install(ROOT, self.project)
        self.assertEqual(result["files"], check_sources(ROOT))
        self.assertEqual(before, {name: result["files"][name] for name in ROOT_PAYLOADS})

    def test_installed_cross_domain_validation_matches_source(self):
        from tsa_tools.validate_tsa import validate
        install(ROOT, self.project)
        self.assertEqual([vars(x) for x in validate(ROOT)],
                         [vars(x) for x in validate(self.dest)])

    def test_partial_conflict_preserved(self):
        target = self.dest / "execution"
        target.mkdir(parents=True)
        old = target / "SKILL.md"
        old.write_text("existing", encoding="utf-8")
        with self.assertRaises(InstallError):
            install(ROOT, self.project)
        self.assertEqual(old.read_text(encoding="utf-8"), "existing")
        self.assertFalse((self.dest / "buildcharacter").exists())

    def test_conflicting_core_payload_is_not_overwritten(self):
        target = self.project / ROOT_PAYLOADS[0]
        target.mkdir()
        old = target / "keep.txt"
        old.write_text("existing", encoding="utf-8")
        with self.assertRaises(InstallError):
            install(ROOT, self.project)
        self.assertEqual(old.read_text(encoding="utf-8"), "existing")
        self.assertFalse((self.dest / "buildcharacter").exists())

    def test_existing_pair_changed_not_overwritten(self):
        install(ROOT, self.project)
        bad = self.dest / "execution" / "SKILL.md"
        bad.write_text("local change", encoding="utf-8")
        with self.assertRaises(InstallError):
            install(ROOT, self.project)
        self.assertEqual(bad.read_text(encoding="utf-8"), "local change")

    def test_tampering_detected(self):
        install(ROOT, self.project)
        (self.dest / "buildcharacter" / "MOTION_AUTHORITY.md").unlink()
        with self.assertRaises(InstallError):
            verify(ROOT, self.project)

    def test_missing_project_root_fails(self):
        with self.assertRaises(InstallError):
            install(ROOT, self.project / "missing")

    def test_source_missing_entry_fails(self):
        with self.assertRaises(InstallError):
            check_sources(self.project)

    def test_extra_file_detected(self):
        install(ROOT, self.project)
        (self.dest / "execution" / "extra.md").write_text("extra", encoding="utf-8")
        with self.assertRaises(InstallError):
            verify(ROOT, self.project)
