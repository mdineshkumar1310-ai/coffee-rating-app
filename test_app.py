import os
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app  # noqa: E402


class CoffeeTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.app = create_app(self.path)
        self.client = self.app.test_client()

    def tearDown(self):
        os.remove(self.path)

    def test_home_page(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_items_seeded(self):
        data = self.client.get("/items").get_json()
        self.assertEqual(len(data), 6)
        self.assertTrue(all(i["votes"] == 0 for i in data))

    def test_no_duplicate_seed_on_restart(self):
        create_app(self.path)
        self.assertEqual(len(self.client.get("/items").get_json()), 6)

    def test_vote_increments_by_one(self):
        r = self.client.post("/items/1/vote")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["votes"], 1)

    def test_vote_404(self):
        r = self.client.post("/items/999/vote")
        self.assertEqual(r.status_code, 404)
        self.assertIn("error", r.get_json())

    def test_sorted_desc(self):
        for _ in range(3):
            self.client.post("/items/3/vote")
        self.client.post("/items/2/vote")
        data = self.client.get("/items").get_json()
        self.assertEqual(data[0]["id"], 3)
        votes = [i["votes"] for i in data]
        self.assertEqual(votes, sorted(votes, reverse=True))

    def test_persistence_after_restart(self):
        self.client.post("/items/1/vote")
        self.client.post("/items/1/vote")
        new_client = create_app(self.path).test_client()
        item = [i for i in new_client.get("/items").get_json() if i["id"] == 1][0]
        self.assertEqual(item["votes"], 2)

    def test_concurrent_votes(self):
        n_threads, per_thread = 10, 20
        errors = []

        def worker():
            c = self.app.test_client()
            for _ in range(per_thread):
                if c.post("/items/1/vote").status_code != 200:
                    errors.append(1)

        threads = [threading.Thread(target=worker) for _ in range(n_threads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])
        item = [i for i in self.client.get("/items").get_json() if i["id"] == 1][0]
        self.assertEqual(item["votes"], n_threads * per_thread)


if __name__ == "__main__":
    unittest.main()
