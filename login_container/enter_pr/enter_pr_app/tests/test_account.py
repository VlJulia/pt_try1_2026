from .base import BaseLoginTestCase


class AccountTests(BaseLoginTestCase):
    """Тесты для страницы аккаунта"""

    def test_account_get_unauthenticated(self):
        """Тест GET аккаунта без аутентификации"""
        response = self.client.get('/account/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_account_get_authenticated(self):
        """Тест GET аккаунта с аутентификацией"""
        self._setup_session()
        response = self.client.get('/account/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'account.html')

    def test_account_context_authenticated(self):
        """Тест контекста страницы аккаунта"""
        session_data = self._setup_session(user_level=2)
        response = self.client.get('/account/')
        self.assertEqual(response.status_code, 200)
        
        context = response.context
        self.assertIn('tasks', context)
        self.assertIn('name', context)
        self.assertIn('user_level', context)
        self.assertEqual(context['user_level'], 2)

    def test_account_invalid_session_token(self):
        """Тест GET аккаунта с невалидным токеном в сессии"""
        session = self.client.session
        session['user_uuid'] = 'invalid-token'
        session.save()
        
        response = self.client.get('/account/')
        self.assertEqual(response.status_code, 302)

    def test_account_empty_tasks_list(self):
        """Тест GET аккаунта с пустым списком задач"""
        self._setup_session(tasks=[])
        response = self.client.get('/account/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'account.html')
