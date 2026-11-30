"""baseline-begin and the stage list in the shipped baseline.md: the flow is written once and every stage resolves."""
import re
import unittest

from helpers import ROOT, read_skill

KIT_BASELINE_MD = ROOT / "skills" / "baseline-init" / "assets" / "kit" / "baseline" / "baseline.md"
STAGE_RE = re.compile(r"^\s+(\d+)\. \*\*([^*]+?)\.\*\* Skill `([a-z-]+)`", re.M)
STAGE_SKILLS = ("baseline-brainstorm", "baseline-begin", "baseline-documentation")


def stages():
    return STAGE_RE.findall(KIT_BASELINE_MD.read_text(encoding="utf-8"))


class StageListTest(unittest.TestCase):
    def test_the_list_is_numbered_in_order_and_names_each_stage_skill(self):
        found = stages()
        self.assertEqual([int(number) for number, _, _ in found], [1, 2, 3])
        self.assertEqual(tuple(skill for _, _, skill in found), STAGE_SKILLS)

    def test_every_named_skill_exists(self):
        for _, name, skill in stages():
            with self.subTest(stage=name):
                self.assertTrue((ROOT / "skills" / skill / "SKILL.md").is_file())

    def test_the_stub_is_not_in_the_list_and_no_stage_is_marked_unbuilt(self):
        text = KIT_BASELINE_MD.read_text(encoding="utf-8")
        self.assertNotIn("baseline-refactor", [skill for _, _, skill in stages()])
        self.assertNotIn("not built", text.lower())

    def test_the_text_states_the_mode_the_triggers_and_that_the_list_is_the_only_order(self):
        text = KIT_BASELINE_MD.read_text(encoding="utf-8")
        for needle in ("`flow`", "`auto`", "`explicit`", "A missing `flow` means `auto`", "`baseline-begin`",
                       "names the baseline or the baseline framework", "only place the order is written"):
            with self.subTest(needle=needle):
                self.assertIn(needle, text)


class BeginSkillTest(unittest.TestCase):
    def test_the_description_carries_the_explicit_and_the_auto_triggers(self):
        description = read_skill("baseline-begin").description
        for needle in ("baseline-begin", "baseline framework", "new work", "auto"):
            with self.subTest(needle=needle):
                self.assertIn(needle, description)

    def test_it_reads_the_list_and_guards_the_explicit_mode(self):
        body = read_skill("baseline-begin").body
        self.assertIn("baseline/baseline.md", body)
        self.assertIn("`explicit`", body)

    def test_the_stage_skills_do_not_name_each_other(self):
        # The order lives once, in baseline.md: a stage skill that names its neighbour is restating it.
        stage_skills = {"baseline-brainstorm", "baseline-documentation"}
        for name in stage_skills:
            body = read_skill(name).body
            for other in stage_skills - {name}:
                with self.subTest(skill=name, other=other):
                    self.assertNotIn(other, body)


if __name__ == "__main__":
    unittest.main()
