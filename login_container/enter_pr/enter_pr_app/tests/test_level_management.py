from .base import BaseLoginTestCase


class LevelManagementTests(BaseLoginTestCase):
    """Тесты для управления уровнем - level_up и second"""

    def test_level_up_post_unauthenticated(self):
        """Тест POST level_up без аутентификации"""
        response = self.client.post('/user_lvl_up', {'answer': 'test_answer'})
        self.assertEqual(response.status_code, 302)

    def test_level_up_post_authenticated(self):
        """Тест POST level_up с аутентификацией"""
        self._setup_session()
        response = self.client.post('/user_lvl_up', {'answer': 'test_answer'})
        self.assertEqual(response.status_code, 302)

    def test_level_up_post_empty_answer(self):
        """Тест POST level_up с пустым ответом"""
        self._setup_session()
        response = self.client.post('/user_lvl_up', {'answer': ''})
        self.assertEqual(response.status_code, 302)

    def test_level_up_post_missing_answer(self):
        """Тест POST level_up без ответа"""
        self._setup_session()
        response = self.client.post('/user_lvl_up', {})
        self.assertEqual(response.status_code, 302)

    def test_level_up_get(self):
        """Тест GET запроса на level_up"""
        self._setup_session()
        response = self.client.get('/user_lvl_up')
        self.assertEqual(response.status_code, 404)

    def test_second_get_unauthenticated(self):
        """Тест GET second без аутентификации"""
        response = self.client.get('/task2/')
        self.assertEqual(response.status_code, 302)

    def test_second_get_low_level(self):
        """Тест GET second с недостаточным уровнем"""
        self._setup_session(user_level=0)
        response = self.client.get('/task2/')
        self.assertEqual(response.status_code, 302)

    def test_second_get_sufficient_level(self):
        """Тест GET second с достаточным уровнем"""
        self._setup_session(user_level=1)
        response = self.client.get('/task2/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'second.html')

    def test_second_context_contains_answer(self):
        """Тест контекста - должен содержать TASK1_ANSWER"""
        self._setup_session(user_level=1)
        response = self.client.get('/task2/')
        self.assertEqual(response.status_code, 200)
        context = response.context
        self.assertIn('TASK1_ANSWER', context)
