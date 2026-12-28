"""`lm.py`: the transformer's arithmetic, the idle as tokens, the rivals and
the rules -- without a capture, and without PyTorch but for the one test
that holds `numpy`'s forward pass to PyTorch's."""
import json
import os
import sys
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lm  # noqa: E402


def random_gpt(tokens=11, context=8, width=8, layers=2, heads=2, extras=(5, 4), seed=3):
    rng = np.random.default_rng(seed)
    w = {"tok": rng.normal(size=(tokens, width)), "pos": rng.normal(size=(context, width)),
         "ln.g": np.ones(width), "ln.b": np.zeros(width), "head.w": rng.normal(size=(width, tokens)), "head.b": np.zeros(tokens)}
    for k, n in enumerate(extras):
        w[f"extra{k}"] = rng.normal(size=(n, width))
    for i in range(layers):
        for name in ("ln1", "ln2"):
            w[f"b{i}.{name}.g"], w[f"b{i}.{name}.b"] = np.ones(width), np.zeros(width)
        for name, a, b in (("qkv", width, 3 * width), ("proj", width, width), ("fc", width, 4 * width), ("out", 4 * width, width)):
            w[f"b{i}.{name}.w"], w[f"b{i}.{name}.b"] = rng.normal(size=(a, b)) * 0.3, rng.normal(size=b) * 0.1
    return lm.Gpt(w, heads)


def stretch(n=900, seed=1, sd=2.0):
    rng = np.random.default_rng(seed)
    cyl = np.array([0, 2, 3, 1] * (n // 4 + 1))[:n]
    step = np.array([-1.2, 1.9, 1.3, -2.0])[cyl] + rng.normal(0, sd, n)
    step = np.round(step / 0.25) * 0.25
    rpm = 800 + np.cumsum(step - step.mean())
    return {"capture": 1, "stop": 0, "rpm": rpm, "cyl": cyl, "step": step, "tok": lm.token(step), "lev": lm.level(rpm)}


class TheModel(unittest.TestCase):
    def test_a_place_sees_nothing_after_it(self):
        g = random_gpt()
        rng = np.random.default_rng(1)
        tok, e0, e1 = rng.integers(0, 11, (3, 8)), rng.integers(0, 5, (3, 8)), rng.integers(0, 4, (3, 8))
        was = g(tok, (e0, e1))
        tok2 = tok.copy()
        tok2[:, 5:] = (tok2[:, 5:] + 1) % 11
        now = g(tok2, (e0, e1))
        np.testing.assert_allclose(was[:, :5], now[:, :5])
        self.assertGreater(np.abs(was[:, 5:] - now[:, 5:]).max(), 1e-3)

    def test_the_last_place_alone_is_the_same_answer(self):
        g = random_gpt()
        rng = np.random.default_rng(2)
        tok, e0, e1 = rng.integers(0, 11, (4, 8)), rng.integers(0, 5, (4, 8)), rng.integers(0, 4, (4, 8))
        np.testing.assert_allclose(g(tok, (e0, e1), last=True), g(tok, (e0, e1))[:, -1], atol=1e-9)

    def test_kept_as_16_bit_floats_and_read_back(self):
        g = random_gpt()
        again = lm.Gpt.from_json(json.loads(json.dumps(g.to_json())))
        self.assertEqual(again.numbers(), g.numbers())
        tok = np.arange(8)[None] % 11
        e = (np.zeros((1, 8), dtype=int), np.zeros((1, 8), dtype=int))
        self.assertLess(np.abs(again(tok, e) - g(tok, e)).max(), 0.05)

    def test_the_same_answer_as_pytorchs(self):
        try:
            import torch
            import teach
        except ImportError:
            self.skipTest("PyTorch is not installed")
        torch.manual_seed(4)
        module = teach.GptT(11, 8, 8, 2, 2, (5, 4)).double()
        for p in module.parameters():
            torch.nn.init.normal_(p, std=0.4)
        tok, e0, e1 = torch.randint(0, 11, (3, 8)), torch.randint(0, 5, (3, 8)), torch.randint(0, 4, (3, 8))
        theirs = module(tok, (e0, e1)).detach().numpy()
        ours = module.export()(tok.numpy(), (e0.numpy(), e1.numpy()))
        np.testing.assert_allclose(ours, theirs, atol=1e-9)


class TheIdleAsTokens(unittest.TestCase):
    def test_a_step_is_a_token_in_halves_of_an_rpm(self):
        np.testing.assert_array_equal(lm.token([0.0, 0.5, -0.5, 0.25, 16.0, 99.0, -99.0]),
                                      [32, 33, 31, 32, 64, 64, 0])
        self.assertEqual(lm.TOKENS, 65)

    def test_the_level_is_against_the_half_turns_before(self):
        rpm = np.array([800.0] * 200 + [810.0] * 200)
        lev = lm.level(rpm)
        self.assertEqual(lev[100], lm.LEVEL)                         # at its own mean
        self.assertEqual(lev[200], lm.LEVEL + 10)                    # ten over the 96 before, all but itself
        self.assertEqual(lev[200 + lm.CONTEXT], lm.LEVEL)            # the mean has come after it
        self.assertEqual(lm.level(np.array([800.0, 900.0]))[1], lm.LEVEL + lm.LEVEL)     # 50 over the two's mean: the edge

    def test_stretches_end_at_a_stop_and_at_a_half_turn_not_heard(self):
        n = 400
        t = {"t": np.arange(n, dtype=float), "capture": np.full(n, 146.0), "stop": np.repeat([0.0, 1.0], n // 2),
             "rpm": np.full(n, 800.0), "step": np.zeros(n), "cyl": np.array([1.0, 3.0, 4.0, 2.0] * (n // 4))}
        self.assertEqual([len(s["rpm"]) for s in lm.stretches(t)], [200, 200])
        t["step"][50] = np.nan
        got = lm.stretches(t)
        self.assertEqual([len(s["rpm"]) for s in got], [149, 200])   # the first fifty are too short a stretch
        self.assertEqual(got[0]["cyl"].min(), 0)

    def test_what_is_asked_is_the_half_turn_that_comes_next(self):
        st = stretch(300)
        tok, lev, cyl, came = lm.windows(st)
        np.testing.assert_array_equal(came[:-1], tok[1:])
        np.testing.assert_array_equal(cyl, st["cyl"][1:])


class TheRivals(unittest.TestCase):
    def setUp(self):
        self.taught = [stretch(4000, 1), stretch(4000, 2)]
        self.each = lm.Each(self.taught)

    def test_each_cylinder_has_its_own_histogram(self):
        self.assertAlmostEqual(float(self.each.p.sum()), 4.0)
        mean = (self.each.p * (np.arange(lm.TOKENS) - lm.EDGE) * lm.HALF).sum(1)
        np.testing.assert_allclose(mean, [-1.2, 1.9, 1.3, -2.0], atol=0.15)

    def test_the_own_histogram_follows_a_stop_twice_as_rough(self):
        rough = stretch(4000, 5, sd=4.0)
        own = lm.Own(self.each)
        self.assertGreater(own.said(rough)[1000:].mean(), self.each.said(rough)[1000:].mean() + 0.05)
        np.testing.assert_allclose(own.table(rough).sum(1), 1.0)

    def test_the_line_finds_a_dependence_planted(self):
        rng = np.random.default_rng(7)
        st = stretch(6000, 3)
        step = st["step"].copy()
        for k in range(1, len(step)):
            step[k] = -0.5 * step[k - 1] + rng.normal(0, 1.0)
        st.update(step=step, tok=lm.token(step))
        line = lm.Line([st])
        self.assertAlmostEqual(line.k[0], -0.5, delta=0.04)
        self.assertAlmostEqual(line.sd, 1.0, delta=0.1)
        self.assertGreater(line.said(st)[500:].mean(), lm.Each([st]).said(st)[500:].mean())
        np.testing.assert_allclose(lm.Line.bell([0.0, 3.0], [1.0, 2.0]).sum(1), 1.0, atol=1e-6)

    def test_the_lines_draw_has_the_spread_and_the_own_histograms_too(self):
        st = stretch(6000, 4)
        line, own = lm.Line(self.taught), lm.Own(self.each)
        at = [3000, 4000]
        for got in (lm.draw_line(line, st, at, 800, 2), lm.draw_own(own, st, at, 800, 2)):
            self.assertEqual(got.shape, (4, 800))
            self.assertAlmostEqual(float(np.diff(got, axis=1).std()), float(st["step"].std()), delta=0.5)


    def test_a_bell_knows_the_bus_speaks_in_quarters(self):
        p = lm.Line.bell([0.0], [2.0])[0]
        self.assertAlmostEqual(p[lm.EDGE] / p[lm.EDGE + 1], 3.0, delta=0.15)          # nought's token holds three quarters, the next one
        rng = np.random.default_rng(3)
        step = np.round(rng.normal(0, 2.0, 200000) / 0.25) * 0.25
        share = np.bincount(lm.token(step), minlength=lm.TOKENS) / len(step)
        np.testing.assert_allclose(p, share, atol=0.004)

    def test_the_table_is_no_worse_than_the_line_or_the_histogram(self):
        line = lm.Line(self.taught)
        table = lm.Table(self.each, line, self.taught)
        st = stretch(4000, 9)
        self.assertGreater(table.said(st).mean(), self.each.said(st).mean() - 0.03)
        again = lm.Table.from_json(self.each, line, json.loads(json.dumps(table.to_json())))
        np.testing.assert_allclose(again.said(st), table.said(st), atol=0.01)


class TheDraw(unittest.TestCase):
    def test_a_draw_goes_on_from_the_prompts_speed_cylinder_by_cylinder(self):
        st = stretch(600)
        g = random_gpt(tokens=lm.TOKENS, context=lm.CONTEXT, extras=(lm.LEVELS, 4))
        got = lm.draw(g, st, [200, 300], 12, 2, seed=1)
        self.assertEqual(got.shape, (4, 12))
        self.assertLessEqual(np.abs(got[:, 0] - st["rpm"][[199, 199, 299, 299]]).max(), lm.EDGE * lm.HALF)
        np.testing.assert_allclose(np.round(np.diff(got, axis=1) / lm.HALF), np.diff(got, axis=1) / lm.HALF)
        np.testing.assert_array_equal(lm.draw(g, st, [200, 300], 12, 2, seed=1), got)          # the same luck

    def test_the_figures_are_the_twins(self):
        st = stretch(2000)
        got = lm.figures(st["rpm"][400:2000], int(st["cyl"][400]))
        self.assertEqual(len(got), len(lm.FIGURES))
        self.assertGreater(got[lm.FIGURES.index("health")], 0)


class TheRules(unittest.TestCase):
    def found(self, mine, other):
        got = {c: {"half_turns": 9000, "the transformer": m, "r": o} for c, (m, o) in enumerate(zip(mine, other), 1)}
        got["all"] = {"half_turns": 27000, "the transformer": sum(mine) / len(mine), "r": sum(other) / len(other)}
        return got

    def test_l1_two_thirds_of_the_captures_and_over_all(self):
        self.assertEqual(lm.gains(self.found((-2.0, -2.0, -2.25), (-2.1, -2.1, -2.2)), "r")[0], "gains")
        self.assertEqual(lm.gains(self.found((-2.0, -2.3, -2.5), (-2.1, -2.1, -2.2)), "r")[0], "does not gain")
        self.assertEqual(lm.gains(self.found((-2.0, -2.0), (-2.1, -2.1)), "r")[0], "too few captures")
        few = self.found((-2.0, -2.0, -2.0), (-2.1, -2.1, -2.1))
        few[3]["half_turns"] = 100
        self.assertEqual(lm.gains(few, "r")[0], "too few captures")

    def test_l2_the_grade_within_a_tenth_and_the_falls_nearer_than_the_lines(self):
        h, f = lm.FIGURES.index("health"), lm.FIGURES.index("falls")

        def row(health, falls, lines):
            car, mine, other = [20.0, 2.0, 4.0, 5.0, 1.0], [0.0] * 5, [0.0] * 5
            mine[h], mine[f], other[f] = health, falls, lines
            return {"the car": car, "the transformer": mine, "line": other}
        found = {1: row(21.0, 3.5, 1.0), 2: row(19.0, 5.0, 2.0), 3: row(26.0, 4.2, 4.1)}
        got = lm.draw_rules(found, "line")
        self.assertEqual(got["grade"], ("the car's", 2, 3))
        self.assertEqual(got["falls"], ("the car's", 2, 3))             # the third: the line's draw is the nearer
        found[2] = row(30.0, 9.0, 2.0)
        got = lm.draw_rules(found, "line")
        self.assertEqual((got["grade"][0], got["falls"][0]), ("not the car's", "not the car's"))


class TheText(unittest.TestCase):
    def test_one_file_in_ten_is_left_out_by_its_name(self):
        names = [f"docs/file{k}.md" for k in range(400)]
        share = sum(map(lm.held_file, names)) / len(names)
        self.assertTrue(0.05 < share < 0.16)
        self.assertEqual(lm.held_file("lab/lm.py"), lm.held_file("lab/lm.py"))

    def test_counting_the_characters_before_tells_more_with_each(self):
        text = b"the idle is rough; the idle is calm; " * 60
        bits = [lm.Counted(text, k).bits(text[:400]) for k in (0, 1, 3)]
        self.assertTrue(bits[0] > bits[1] > bits[2])
        self.assertLess(bits[2], 0.5)

    def test_the_models_bits_are_eight_when_it_knows_nothing(self):
        g = random_gpt(tokens=256, context=16, extras=())
        for k in g.w:
            g.w[k] = g.w[k] * 0.0 + (1.0 if k.endswith(".g") else 0.0)
        self.assertAlmostEqual(lm.text_bits(g, b"any text at all, forty characters or so!"), 8.0, places=6)


    def test_what_it_says_goes_by_the_seed_and_the_warmth(self):
        g = random_gpt(tokens=256, context=16, extras=())
        self.assertEqual(lm.say(g, "The ", 20, seed=1), lm.say(g, "The ", 20, seed=1))
        self.assertNotEqual(lm.say(g, "The ", 20, seed=1), lm.say(g, "The ", 20, seed=2))
        self.assertEqual(lm.say(g, "The ", 20, seed=1, warmth=1e-4), lm.say(g, "The ", 20, seed=2, warmth=1e-4))
        self.assertTrue(lm.say(g, "The ", 5).startswith("The "))


class TheKeptModel(unittest.TestCase):
    """`lab/idle-lm.json`: the model as kept, and its verdicts the rules on
    its own figures."""

    @classmethod
    def setUpClass(cls):
        if not os.path.isfile(lm.KEPT):
            raise unittest.SkipTest("no model is kept")
        with open(lm.KEPT, encoding="utf-8") as fh:
            cls.kept = json.load(fh)

    def test_it_is_the_model_the_file_says(self):
        g = lm.Gpt.from_json(self.kept["net"])
        self.assertEqual(g.numbers(), self.kept["numbers"])
        self.assertEqual((g.context, g.width, g.layers, g.heads), (lm.CONTEXT, lm.WIDTH, lm.LAYERS, lm.HEADS))
        self.assertFalse(set(self.kept["learnt_from"]) & set(lm.DEVELOPED))
        self.assertTrue(set(self.kept["learnt_from"]) <= set(lm.TAUGHT))

    def test_the_verdicts_are_the_rules_on_its_figures(self):
        d = self.kept["developed"]
        like = {(int(c) if c != "all" else c): v for c, v in d["likelihood"].items()}
        for name, verdict in d["L1"].items():
            self.assertEqual(list(lm.gains(like, name)), verdict)
        again = lm.draw_rules(d["drawn"], lm.Line.name)
        self.assertEqual({k: list(v) for k, v in again.items()}, d["L2"])


if __name__ == "__main__":
    unittest.main()
