"""Tests for finding problems before a film is made, and for facing the front again after following someone closely.

    python -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dramaengine import render
from dramaengine.stage import Source
from dramaengine.timing import Moved, Said, carried_notes, jump_notes, overtaken_notes, unheard_notes, walk_notes
from test_stage import HOME, ScriptCase


class FacingTheFrontAgain(ScriptCase):
    def heard_after(self, listening):
        world = self.world(HOME + "[put: Mara, ahead 0.5]\n[put: Keeper at stove]\n[follow: Mara, closely]\n"
                           "[face: Mara, angle 180]\n" + listening)
        world.finish(20)
        return float(world.heard(Source(position=(1.0, 0.0), place="kitchen"), 15, 0.02)[0][0])

    def test_the_room_does_not_turn_with_someone_we_no_longer_hear_through(self):
        for listening in ("[follow: Mara]\n[face: Mara, angle 90]", "[listener: middle]\n[face: Mara, angle 180]"):
            self.assertAlmostEqual(self.heard_after(listening), 90, delta=1)

    def test_following_closely_still_turns(self):
        self.assertAlmostEqual(abs(self.heard_after("")), 63.4, delta=1)


class Foreseeing(ScriptCase):
    def foreseen(self, text):
        script = self.read(text)
        with mock.patch.object(render.tts, "synthesize", side_effect=AssertionError("nothing should be spoken")):
            return " ".join(words for _, words in render.foresee(script))

    def test_a_good_script(self):
        self.assertEqual(self.foreseen(HOME + "[put: Mara at stove]\nMara: Hello, all of you."), "")
        self.assertEqual([p.name for p in self.folder.iterdir()], ["script.txt"])

    def test_a_quiet_line_is_quoted(self):
        lines = "Mara: Hello, all of you.\n" * 3
        said = self.foreseen(lines + "Keeper (volume 10): Nobody can hear me.")
        self.assertIn("quieter than the other lines", said)
        self.assertIn('says "Nobody can hear me."', said)

    def test_a_quiet_sound(self):
        self.assertIn("too quiet to hear", self.foreseen("Mara: Hello, all of you.\n[sound: beep, volume 1]"))

    def test_a_line_that_would_startle_someone(self):
        lines = "Mara: Hello, all of you.\n" * 4 + "Keeper: I am over here.\n"
        self.assertIn('says "Wait for me."', self.foreseen(lines + "Keeper (volume 300): Wait for me."))
        self.assertNotIn("startle", self.foreseen(lines + "Keeper (shout, volume 300): Wait for me."))
        self.assertNotIn("startle", self.foreseen(lines + "Keeper (loud): Wait for me."))
        self.assertNotIn("startle", self.foreseen(lines + "Keeper (volume 300): Wait for me.\n" * 2))

    def levels(self, setting):
        script = self.read(setting + HOME + "[put: Mara, ahead 0.4]\n[put: Keeper, back 3]\n[listener: middle]\n"
                           "Mara: Hello, all of you.\nKeeper: Hello, all of you.\nKeeper (loud): Hello, all of you.\n")
        with mock.patch.object(render.mixcheck, "loudness_notes", side_effect=lambda speech, *_: self.kept.append(speech) or []):
            self.kept = []
            render.foresee(script)
        return [lv for _, lv, _ in self.kept[0]]

    def test_even_voices(self):
        near, far, loud, _ = self.levels("")
        self.assertGreater(near - far, 8)
        near, far, loud, _ = self.levels("Even voices: on\n")
        self.assertLess(near - far, 8.1)
        self.assertGreater(near - far, 6.5)   # but across the room still sounds further away
        self.assertGreater(loud - far, 3)   # loud is still louder



class ComingClose(ScriptCase):
    BESIDE = HOME + "[put: Mara, ahead 0.5]\n[put: Keeper at Mara, angle -40, distance 0.75]\n[follow: Mara, closely]\n"

    def heard(self, text, near=True):
        world = self.world(self.BESIDE + text)
        world.finish(world.time + 1)
        angle, distance, *_ = world.heard(world.find("Keeper"), 7.5, world.time - 7.5, near=near)
        return angle, distance

    def test_leaning_is_smooth_and_ends_close(self):
        angle, distance = self.heard("[lean: Keeper at Mara, angle -20, distance 0.3]\n")
        self.assertAlmostEqual(angle[0], -40, delta=1)
        self.assertAlmostEqual(angle[-1], -20, delta=1)
        self.assertAlmostEqual(distance[-1], 0.3, delta=0.02)
        self.assertLess(np.abs(np.diff(angle)).max(), 2)

    def test_only_voices_come_nearer(self):
        self.assertEqual(self.heard("[lean: Keeper at Mara, angle -20, distance 0.3]\n", near=False)[1][-1], 0.8)

    def test_leaning_away_again(self):
        angle, distance = self.heard("[lean: Keeper at Mara, angle -20, distance 0.3]\n[pause 2]\n"
                                     "[lean: Keeper at Mara, angle -40, distance 0.75]\n")
        self.assertAlmostEqual(angle[-1], -40, delta=1)
        self.assertAlmostEqual(distance[-1], 0.8, delta=0.02)

    def test_not_nose_to_nose_with_someone_who_turned_to_them(self):
        angle, _ = self.heard("[face: Mara to Keeper]\n[pause 1]\n[pause 1]\n[lean: Keeper at Mara, angle 20, distance 0.3]\n")
        self.assertAlmostEqual(angle[-1], 20, delta=2)

    def test_the_one_who_leans_keeps_facing_the_same_way(self):
        world = self.world(self.BESIDE + "[lean: Mara at Keeper, angle 20, distance 0.3]\n")
        world.finish(world.time + 1)
        self.assertLess(np.abs(world._turned).max(), 1e-6)

    def test_leaning_right_after_a_long_walk(self):
        self.world(HOME + "[put: Mara, ahead 0.5]\n[put: Keeper at porch]\n[open: front door]\n[move: Keeper to Mara]\n"
                   "[lean: Keeper at Mara, angle -20, distance 0.3]\n")

    def test_a_hug_from_too_far_away(self):
        rules = render.house_rules.Rules(close=["click*"])
        with mock.patch.object(render.house_rules, "load", return_value=rules):
            def noted(more):
                return " ".join(words for _, words in render.foresee(self.read(self.BESIDE + more + "[sound: click, at Mara]\nKeeper: Hello.\n")))
            self.assertIn("nobody is close enough", noted(""))
            self.assertNotIn("nobody is close enough", noted("[lean: Keeper at Mara, angle -20, distance 0.3]\n"))


class NearTheMiddle(ScriptCase):
    PAIR = HOME + "[put: Mara, ahead 0.5]\n[put: Keeper at Mara, angle -40, distance 0.75]\n[listener: between Mara and Keeper]\n"

    def sides(self, text, near=True):
        world = self.world(self.PAIR + text)
        world.finish(world.time + 1)
        return world, [world.heard(world.find(n), 40, 1, near=near) for n in ("Mara", "Keeper")]

    def test_two_people_are_side_by_side(self):
        _, (mara, keeper) = self.sides("")
        self.assertAlmostEqual(mara[0][-1], -25, delta=2)
        self.assertAlmostEqual(keeper[0][-1], 25, delta=2)

    def test_we_stay_put_when_one_leaves(self):
        world, (mara, _) = self.sides("[move: Keeper to sink]\n")
        self.assertAlmostEqual(mara[0][-1], -25, delta=2)

    def test_both_come_nearer_when_they_touch(self):
        _, (mara, keeper) = self.sides("[lean: Keeper at Mara, angle -20, distance 0.3]\n")
        self.assertLess(mara[1][-1], 0.5)
        self.assertLess(keeper[1][-1], 0.5)
        self.assertLess(keeper[0][-1] - mara[0][-1], 25)
        self.assertGreater(keeper[0][-1] - mara[0][-1], 10)

    def test_holding_hands_is_nearer_too(self):
        _, (mara, _) = self.sides("[lean: Keeper at Mara, angle -30, distance 0.5]\n")
        self.assertAlmostEqual(mara[1][-1], 0.58, delta=0.03)

    def test_no_voice_is_far_out_to_a_side(self):
        around = np.linspace(-720, 720, 2881)
        drawn = render.effects.restrain(around, np.full(len(around), 25.0))
        self.assertLessEqual(np.abs(drawn).max(), 25)
        self.assertLess(np.abs(np.diff(drawn)).max(), 0.6)
        self.assertGreater(render.effects.restrain(np.array([90.0]), 25.0)[0], 20)
        self.assertLess(render.effects.restrain(np.array([-140.0]), 25.0)[0], -20)

    def test_someone_in_another_place(self):
        script = self.read(HOME + "[put: Mara at sink]\n[put: Keeper at porch]\n[listener: between Mara and Keeper]\nMara: Hello.\n")
        _, problems = render.rehearse(script)
        self.assertIn("different places", str(problems[0]))


class Notes(unittest.TestCase):
    lines = [Said(0, 2, "L001 Mara", "Hello.", "Hall"), Said(10, 12, "L002 Mara", "Hello again.", "Hall")]

    def test_a_drawn_out_walk(self):
        self.assertEqual(walk_notes([Moved("Mara", 0, 11, "couch", False, stretch=4)]), [])
        self.assertEqual(walk_notes([Moved("Mara", 0, 20, "couch", False)]), [])
        self.assertIn("drawn out to 20 seconds", walk_notes([Moved("Mara", 0, 20, "couch", False, stretch=4)])[0][1])

    def test_a_sound_carried_along(self):
        moves = [Moved("Mara", 5, 8, "couch", False)]
        self.assertIn("still going for 4.0 seconds", carried_notes([(1, 9, "stir", "Mara")], moves)[0][1])
        self.assertEqual(carried_notes([(1, 5.5, "stir", "Mara"), (1, 9, "stir", "Keeper"), (5, 9, "steps", "Mara")], moves), [])

    def test_overtaking(self):
        first = Moved("Mara", 0, 5, "hall doorway", True)
        self.assertIn("1.0 seconds sooner", overtaken_notes([first, Moved("Keeper", 1, 4, "hall doorway", True)])[0][1])
        for name, begin, end, to in (("Keeper", 1, 6, "hall doorway"), ("Keeper", 1, 4, "sink"), ("Keeper", 0, 4, "hall doorway")):
            self.assertEqual(overtaken_notes([first, Moved(name, begin, end, to, False)]), [])

    def test_someone_nobody_heard_come_in(self):
        puts, lines = [(0, "Mara", "hall doorway", "Hall")], [Said(5, 8, "L001 Keeper", "Mara stands in the doorway.", "Hall")]
        self.assertIn("hasn't been heard yet", unheard_notes(puts, [], lines)[0][1])
        self.assertEqual(unheard_notes(puts, [Moved("Mara", 5, 7, "sink", False)], lines), [])
        self.assertEqual(unheard_notes(puts, [], [Said(1, 2, "L000 Mara", "Hello.", "Hall")] + lines), [])

    def test_a_jump(self):
        where = {"Mara": [(0.0, 0.0)] * 10 + [(2.0, 0.0)] * 20}
        self.assertEqual(jump_notes(where, [], self.lines, [], [0.0])[0][0], 5.0)
        self.assertEqual(jump_notes(where, [Moved("Mara", 4.5, 5, "couch", False)], self.lines, [], [0.0]), [])
        self.assertEqual(jump_notes(where, [], self.lines, [], [0.0, 5.0]), [])   # a new scene

    def test_listening_from_somewhere_else_during_a_line(self):
        self.assertIn("L002 Mara", jump_notes({}, [], self.lines, [11], [0.0])[0][1])
        self.assertEqual(jump_notes({}, [], self.lines, [6], [0.0]), [])


if __name__ == "__main__":
    unittest.main()
