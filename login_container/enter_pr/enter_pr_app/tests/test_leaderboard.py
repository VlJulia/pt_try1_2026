from .base import BaseLoginTestCase


class LeaderboardTests(BaseLoginTestCase):
    """Тесты для таблицы лидеров"""

    def test_leaderboard_get_unauthenticated(self):
        """Тест GET leaderboard без аутентификации"""
        response = self.client.get('/leaderboard/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'leaderboard.html')

    def test_leaderboard_get_authenticated(self):
        """Тест GET leaderboard с аутентификацией"""
        self._setup_session()
        response = self.client.get('/leaderboard/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'leaderboard.html')

    def test_leaderboard_context(self):
        """Тест контекста leaderboard"""
        response = self.client.get('/leaderboard/')
        self.assertEqual(response.status_code, 200)
        
        context = response.context
        self.assertIn('players', context)
        self.assertIsInstance(context['players'], list)

    def test_leaderboard_multiple_sessions(self):
        """Тест leaderboard с несколькими активными сессиями"""
        self._setup_session(name='player_1')
        response1 = self.client.get('/leaderboard/')
        self.assertEqual(response1.status_code, 200)
        
        response2 = self.client.get('/leaderboard/')
        self.assertEqual(response2.status_code, 200)
