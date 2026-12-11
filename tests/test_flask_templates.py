import os
import unittest

os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("SUPABASE_URL", "http://127.0.0.1:54321")
os.environ.setdefault("SUPABASE_KEY", "sb_publishable_test")

from app import app


class FlaskTemplateTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_page_routes_render(self):
        for path in (
            "/",
            "/services",
            "/login",
            "/register",
            "/qr-scanner",
            "/community",
            "/about",
            "/contact",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)

    def test_error_page_renders(self):
        response = self.client.get("/not-a-page")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"Page not found", response.data)


if __name__ == "__main__":
    unittest.main()
