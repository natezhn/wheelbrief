import unittest

from wheelbrief.core import DATA, assess, compare, coverage

TARGETS = ["windows-x64", "debian12-x64"]
DATE = "2027-01-01"


class Cases(unittest.TestCase):
    def test_pins(self):
        result = assess(["numpy==2.5.5", "orjson==3.13.0"], TARGETS, "2029-12-31", True)
        self.assertEqual(result["eligible"], ["3.14.11"])
        self.assertIn("orjson==3.13.0", result["gaps"]["3.15.3"]["debian12-x64"])
        self.assertTrue(
            result["proof"]["numpy==2.5.5"]["artifacts"]["3.14.11"][
                "windows-x64"
            ].endswith(".whl")
        )

    def test_none(self):
        result = assess(["uvloop==0.24.0"], TARGETS, DATE)
        self.assertEqual(result["status"], "no_candidate")

    def test_no_guess(self):
        for pin in ("numpy==9.1", "unlisted==1.0"):
            result = assess([pin], TARGETS, DATE)
            self.assertEqual(result["unknown"], [pin])
            self.assertFalse(result["eligible"])
            self.assertEqual(
                compare([pin], [pin], TARGETS, DATE)["status"], "incomplete"
            )

    def test_boundary(self):
        self.assertFalse(
            assess(["requests==2.34.2"], TARGETS, "2031-10-31")["eligible"]
        )

    def test_normalize(self):
        a = assess(["Pydantic_Core==2.27.2"], TARGETS, DATE)
        self.assertEqual(a["checked"], ["pydantic-core==2.27.2"])

    def test_reject(self):
        for bad in (
            [],
            ["numpy"],
            ["a>=2"],
            ["a==1.0", "A==1.0"],
            ["file:///tmp/something"],
        ):
            with self.assertRaises(ValueError):
                assess(bad, TARGETS, DATE)
        with self.assertRaises(ValueError):
            compare(["numpy==2.1.3"], ["pandas==2.2.3"], TARGETS, DATE)

    def test_upgrade(self):
        result = compare(["numpy==2.1.3"], ["numpy==2.5.5"], TARGETS, DATE)
        self.assertIn("3.11.18", result["before"])
        self.assertNotIn("3.11.18", result["after"])
        self.assertIn("3.14.11", result["after"])
        self.assertEqual(len(result["new_gaps"]), 2)

    def test_every_cell(self):
        n = 0
        for name, versions in coverage()["versions"].items():
            for version in versions:
                pin = name + "==" + version
                for system in DATA["systems"]:
                    result = assess([pin], [system], "2020-01-01", True)
                    for py in DATA["python"]:
                        f = result["proof"][pin]["artifacts"][py][system]
                        self.assertEqual(bool(f), py in result["eligible"])
                        self.assertEqual(not f, py in result["gaps"])
                        n += 1
        self.assertGreater(n, 960)
        self.assertEqual(n, 24 * sum(map(len, DATA["releases"].values())))
