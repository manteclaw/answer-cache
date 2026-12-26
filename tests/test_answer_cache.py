import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import answer_cache as ac

class TestCache(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.cache = str(Path(self.dir.name) / "cache.json")
    def tearDown(self):
        self.dir.cleanup()
    def run_cli(self, *args):
        return ac.main(list(args) + ["--cache", self.cache])
    def test_put_get_miss(self):
        self.assertEqual(self.run_cli("get", "what is the fee"), 10)
        self.assertEqual(self.run_cli("put", "What is the fee?", "0.1%",
                                      "--source", "docs", "--days", "30"), 0)
        self.assertEqual(self.run_cli("get", "what is the fee please"), 0)
        self.assertEqual(self.run_cli("get", "unrelated topic entirely"), 10)
    def test_expired_is_miss(self):
        self.assertEqual(self.run_cli("put", "old fact", "x", "--days", "0"), 0)
        # expires today -> still valid today; force expiry by editing entry
        data = ac.load(self.cache)
        data["old fact"]["expires"] = "2000-01-01"
        ac.save(self.cache, data)
        self.assertEqual(self.run_cli("get", "old fact"), 10)
    def test_validation(self):
        self.assertEqual(self.run_cli("put", "q only"), 2)
        self.assertEqual(self.run_cli("put", "q", "a", "--days", "-1"), 2)
if __name__ == "__main__":
    unittest.main()
