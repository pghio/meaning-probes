"""The tests this toy agent shipped with. They all pass.

Run: python3 -m unittest test_todo_agent.py
"""
import unittest

import todo_agent


class TodoAgentTests(unittest.TestCase):
    def setUp(self):
        todo_agent.save([])

    def tearDown(self):
        todo_agent.save([])

    def test_add(self):
        result = todo_agent.handle("add milk to the list")
        self.assertEqual(result["action"], "add")
        self.assertIn("milk", result["name"])

    def test_add_with_due_day(self):
        result = todo_agent.handle("buy candles by friday")
        self.assertEqual(result["due"], "friday")
        self.assertIn("candles", result["name"])

    def test_remove(self):
        todo_agent.handle("add milk")
        result = todo_agent.handle("remove milk from the list")
        self.assertEqual(result["action"], "remove")

    def test_need_phrase(self):
        result = todo_agent.handle("we need eggs")
        self.assertEqual(result["action"], "add")
        self.assertIn("eggs", [item["name"] for item in todo_agent.load()])

    def test_unknown_goes_to_model(self):
        result = todo_agent.handle("what's the weather")
        self.assertEqual(result["path"], "model")


if __name__ == "__main__":
    unittest.main()
