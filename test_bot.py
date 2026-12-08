import unittest
from bot import route

class MenuTests(unittest.TestCase):
    def test_navigation(self):
        action = 'back_to_stages'
        for prefix in ('stg:', 'grd:', 'sbj:', 'lsn:'):
            _, keyboard = route(action)
            action = keyboard.keyboard[0][0].callback_data
            self.assertTrue(action.startswith(prefix))
        self.assertIn('triangle', route(action)[0])

    def test_unknown_lesson(self):
        self.assertEqual(route('lsn:x:y:z')[0], 'Menu expired. Choose a stage:')
