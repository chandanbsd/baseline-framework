"""Migration 0.2.0-to-0.3.0: a before-and-after fixture, and the whole update path through update.py."""
import re
import unittest

from helpers import TempRepoCase, run, skill_dir, snapshot

INIT = skill_dir("baseline-init") / "scripts" / "init.py"
UPDATE = skill_dir("baseline-init") / "scripts" / "update.py"
MIGRATION = skill_dir("baseline-init") / "migrations" / "0.2.0-to-0.3.0"
MIGRATE = MIGRATION / "migrate.py"
BEFORE = b"baseline_version: 0.2.0\ndocuments_skipped: [deployment]\n"
AFTER = BEFORE + b"flow: auto\n"


class MigrateTest(TempRepoCase):
    def make(self, content=BEFORE):
        path = self.t / "baseline" / "baseline.yml"
        path.parent.mkdir(parents=True)
        path.write_bytes(content)
        return path

    def test_before_and_after(self):
        path = self.make()
        r = run(MIGRATE, self.t, "--confirm")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(path.read_bytes(), AFTER)
        self.assertIn("added flow: auto", r.stdout)

    def test_the_dry_run_says_what_it_would_do_and_changes_nothing(self):
        self.make()
        before = snapshot(self.t)
        r = run(MIGRATE, self.t, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("add flow: auto to baseline/baseline.yml", r.stdout)
        self.assertEqual(snapshot(self.t), before)

    def test_a_flow_already_set_is_never_overwritten(self):
        for line in (b"flow: explicit\n", b"flow: auto\n", b"flow:   explicit  # kept\n"):
            with self.subTest(line=line):
                path = self.t / "baseline" / "baseline.yml"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(BEFORE + line)
                for mode in ("--dry-run", "--confirm"):
                    r = run(MIGRATE, self.t, mode)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertIn("already set", r.stdout)
                self.assertEqual(path.read_bytes(), BEFORE + line)

    def test_a_second_run_changes_nothing(self):
        path = self.make()
        run(MIGRATE, self.t, "--confirm")
        r = run(MIGRATE, self.t, "--confirm")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(path.read_bytes(), AFTER)

    def test_a_missing_final_newline_is_added_before_the_new_line(self):
        path = self.make(b"baseline_version: 0.2.0\ndocuments_skipped: []")
        self.assertEqual(run(MIGRATE, self.t, "--confirm").returncode, 0)
        self.assertEqual(path.read_bytes(), b"baseline_version: 0.2.0\ndocuments_skipped: []\nflow: auto\n")

    def test_crlf_line_endings_are_kept(self):
        path = self.make(b"baseline_version: 0.2.0\r\ndocuments_skipped: []\r\n")
        self.assertEqual(run(MIGRATE, self.t, "--confirm").returncode, 0)
        data = path.read_bytes()
        self.assertEqual(data, b"baseline_version: 0.2.0\r\ndocuments_skipped: []\r\nflow: auto\r\n")
        self.assertIsNone(re.search(rb"(?<!\r)\n", data))

    def test_a_block_list_of_documents_skipped_keeps_its_items(self):
        path = self.make(b"baseline_version: 0.2.0\ndocuments_skipped:\n  - deployment\n")
        self.assertEqual(run(MIGRATE, self.t, "--confirm").returncode, 0)
        self.assertEqual(path.read_bytes(), b"baseline_version: 0.2.0\ndocuments_skipped:\n  - deployment\nflow: auto\n")

    def test_the_result_passes_the_shipped_check(self):
        run(INIT, self.t)
        (self.t / "baseline" / "baseline.yml").write_bytes(BEFORE)
        run(MIGRATE, self.t, "--confirm")
        r = run(self.t / "baseline" / "check.py", env={"PATH": str(self.t)})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_missing_baseline_yml_fails_without_a_traceback(self):
        r = run(MIGRATE, self.t, "--confirm")
        self.assertEqual(r.returncode, 1)
        self.assertIn("baseline.yml", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_a_non_utf8_baseline_yml_fails_and_is_left_alone(self):
        path = self.make(b"baseline_version: 0.2.0\ndocuments_skipped: [] # caf\xe9\n")
        r = run(MIGRATE, self.t, "--confirm")
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(path.read_bytes(), b"baseline_version: 0.2.0\ndocuments_skipped: [] # caf\xe9\n")

    def test_a_bad_command_line_exits_2(self):
        self.assertEqual(run(MIGRATE, self.t).returncode, 2)
        self.assertEqual(run(MIGRATE, self.t, "--maybe").returncode, 2)

    def test_it_ships_instructions_that_put_the_question_to_the_engineer(self):
        text = (MIGRATION / "MIGRATION.md").read_text(encoding="utf-8")
        for needle in ("`auto`", "`explicit`", "recommend `auto`", "flow: explicit"):
            with self.subTest(needle=needle):
                self.assertIn(needle, text)


class UpdatePathTest(TempRepoCase):
    """A repository at 0.2.0 goes to 0.3.0 through plan, apply and finish, with the real migrations folder."""

    def setUp(self):
        super().setUp()
        self.assertEqual(run(INIT, self.t).returncode, 0)
        self.config = self.t / "baseline" / "baseline.yml"
        self.config.write_text("baseline_version: 0.2.0\ndocuments_skipped: []\n")
        for rel in ("baseline/baseline.md", "baseline/check.py", ".github/workflows/baseline.yml"):
            path = self.t / rel
            path.write_text(re.sub(r"version=\S+", "version=0.2.0", path.read_text(), count=1))

    def upd(self, command, *args):
        return run(UPDATE, command, self.t, *args, "--installed-version", "0.3.0")

    def test_plan_names_the_migration_its_instructions_and_its_dry_run(self):
        r = self.upd("plan")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("migration 0.2.0-to-0.3.0", r.stdout)
        self.assertIn("instructions: 0.2.0-to-0.3.0/MIGRATION.md", r.stdout)
        self.assertIn("  add flow: auto to baseline/baseline.yml", r.stdout)

    def test_the_default_path_ends_at_0_3_0_with_flow_auto(self):
        self.assertEqual(self.upd("apply", "0.2.0-to-0.3.0").returncode, 0)
        self.assertEqual(self.config.read_text(), "baseline_version: 0.3.0\ndocuments_skipped: []\nflow: auto\n")
        self.assertEqual(self.upd("finish").returncode, 0)
        self.assertIn("version=0.3.0", (self.t / "baseline" / "baseline.md").read_text().splitlines()[0])
        r = self.upd("plan")
        self.assertIn("up to date", r.stdout)
        self.assertNotIn("migration", r.stdout)

    def test_a_flow_the_agent_wrote_before_apply_is_kept(self):
        self.config.write_text("baseline_version: 0.2.0\ndocuments_skipped: []\nflow: explicit\n")
        self.assertEqual(self.upd("apply", "0.2.0-to-0.3.0").returncode, 0)
        self.assertEqual(self.config.read_text(), "baseline_version: 0.3.0\ndocuments_skipped: []\nflow: explicit\n")

    def test_a_repository_already_at_0_3_0_has_no_pending_migration(self):
        self.config.write_text("baseline_version: 0.3.0\ndocuments_skipped: []\nflow: auto\n")
        r = self.upd("plan")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("migration", r.stdout)


if __name__ == "__main__":
    unittest.main()
