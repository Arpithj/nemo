import re
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from app import create_app
from app.db import add_item, connect, create_tables

TODAY = date.today().isoformat()
ITEM = {
    "kind": "lost", "title": "Blue umbrella", "category": "Other", "place": "Library",
    "happened_on": TODAY, "description": "Has a wooden handle", "contact": "owner@example.com",
}


class NemoTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.db"
        con = connect(self.path)
        create_tables(con)
        con.close()
        app = create_app(DATABASE=self.path, SECRET_KEY="test", ADMIN_PIN="4321", HIDE_AFTER_DAYS=30, TESTING=True)
        self.client = app.test_client()

    def add(self, **changes):
        con = connect(self.path)
        result = add_item(con, **{**ITEM, "reported_on": TODAY, **changes})
        con.commit()
        con.close()
        return result

    def test_report_message_and_return(self):
        page = self.client.post("/report", data=ITEM)
        self.assertEqual(page.status_code, 201)
        code = re.search(r'class="code">(\w+)<', page.text).group(1)
        self.assertIn("Blue umbrella", self.client.get("/").text)

        self.client.post("/items/1/claim", data={"name": "Ravi", "contact": "ravi@example.com", "message": "Found it"})
        self.assertNotIn("ravi@example.com", self.client.get("/items/1").text)
        self.assertEqual(self.client.post("/items/1/manage", data={"code": "WRONG"}).status_code, 403)
        self.assertIn("ravi@example.com", self.client.post("/items/1/manage", data={"code": code}).text)

        self.client.post("/items/1/manage", data={"code": code, "action": "returned"})
        self.assertNotIn("Blue umbrella", self.client.get("/").text)

    def test_bad_report_is_rejected(self):
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        for change in ({"title": " "}, {"kind": "sold"}, {"category": "Pets"}, {"happened_on": tomorrow}, {"happened_on": "x"}):
            with self.subTest(change):
                self.assertEqual(self.client.post("/report", data={**ITEM, **change}).status_code, 400)

    def test_old_items_are_hidden(self):
        self.add(reported_on=(date.today() - timedelta(days=31)).isoformat())
        self.assertNotIn("Blue umbrella", self.client.get("/").text)

    def test_possible_matches(self):
        self.add()
        self.add(kind="found", title="Umbrella", description="Left on a chair")
        self.add(kind="found", title="Red scarf", description="Wool")
        page = self.client.get("/items/1").text
        self.assertIn('href="/items/2"', page)
        self.assertNotIn('href="/items/3"', page)

    def test_api_hides_private_fields(self):
        _, code = self.add()
        response = self.client.get("/api/items?kind=lost&q=umbrella")
        self.assertEqual(len(response.json), 1)
        self.assertNotIn("owner@example.com", response.text)
        self.assertNotIn(code, response.text)

    def test_admin_needs_pin(self):
        self.add(title="=1+1")
        self.assertEqual(self.client.get("/admin/export.csv").status_code, 302)
        self.client.post("/admin/login", data={"pin": "0000"})
        self.assertEqual(self.client.post("/admin/items/1/delete").location, "/admin/login")
        self.client.post("/admin/login", data={"pin": "4321"})
        self.assertIn(",'=1+1,", self.client.get("/admin/export.csv").text)
        self.client.post("/admin/items/1/delete")
        self.assertEqual(self.client.get("/items/1").status_code, 404)


if __name__ == "__main__":
    unittest.main()
