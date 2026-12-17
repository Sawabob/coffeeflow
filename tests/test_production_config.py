from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from coffeeflow import create_app


class ProductionConfigTest(TestCase):
    def test_production_settings_follow_environment_and_disable_debug(self):
        with TemporaryDirectory() as directory:
            database = Path(directory) / 'alternate.sqlite3'
            environment = {
                'COFFEEFLOW_ENV': 'production',
                'COFFEEFLOW_SECRET_KEY': 'configuration-tests-only-high-entropy-placeholder',
                'COFFEEFLOW_DATABASE': str(database),
                'COFFEEFLOW_DEMO': '1',
                'FLASK_DEBUG': '1',
            }
            with patch.dict('os.environ', environment, clear=True):
                app = create_app()
                self.assertFalse(app.debug)
                self.assertEqual(app.config['DATABASE'], str(database))
                self.assertTrue(app.config['SESSION_COOKIE_SECURE'])
                client = app.test_client()
                self.assertIn('Навчальний стенд'.encode(), client.get('/').data)
                self.assertIn('Secure', client.get('/api/v1/auth/csrf').headers['Set-Cookie'])
                self.assertEqual(app.test_cli_runner().invoke(args=['init-db']).exit_code, 0)
                self.assertTrue(database.exists())

            environment.update(COFFEEFLOW_DEMO='0', COFFEEFLOW_HTTPS='0')
            with patch.dict('os.environ', environment, clear=True):
                app = create_app()
                self.assertFalse(app.config['SESSION_COOKIE_SECURE'])
                self.assertNotIn('Навчальний стенд'.encode(), app.test_client().get('/').data)

    def test_production_requires_secret_in_environment(self):
        with patch.dict('os.environ', {'COFFEEFLOW_ENV': 'production'}, clear=True):
            with self.assertRaisesRegex(RuntimeError, 'Set COFFEEFLOW_SECRET_KEY'):
                create_app()

    def test_demo_seeding_is_repeatable_and_keeps_existing_catalog(self):
        with TemporaryDirectory() as directory:
            app = create_app({
                'TESTING': True,
                'DATABASE': str(Path(directory) / 'coffeeflow.sqlite3'),
                'SECRET_KEY': 'configuration-tests-only-high-entropy-placeholder',
            })
            runner = app.test_cli_runner()
            self.assertEqual(runner.invoke(args=['init-db']).exit_code, 0)
            self.assertEqual(runner.invoke(args=['seed-demo', '--if-empty']).exit_code, 0)
            first = app.test_client().get('/api/v1/products').get_json()
            repeat = runner.invoke(args=['seed-demo', '--if-empty'])
            self.assertEqual(repeat.exit_code, 0, repeat.output)
            self.assertEqual(first['total'], 3)
            self.assertEqual(app.test_client().get('/api/v1/products').get_json(), first)
