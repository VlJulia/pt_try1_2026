from .base import BaseLoginTestCase


class TaskManagementTests(BaseLoginTestCase):
    """Тесты для управления задачами - refresh_token и redirect_to_task"""

    def test_refresh_token_get_unauthenticated(self):
        """Тест GET refresh_token без аутентификации"""
        response = self.client.get('/refresh_token/')
        self.assertEqual(response.status_code, 302)

    def test_refresh_token_post_unauthenticated(self):
        """Тест POST refresh_token без аутентификации"""
        response = self.client.post('/refresh_token/', {
            'id_task': 0,
            'task_token': 'some_token'
        })
        self.assertEqual(response.status_code, 302)

    def test_refresh_token_post_authenticated(self):
        """Тест POST refresh_token с аутентификацией"""
        self._setup_session()
        response = self.client.post('/refresh_token/', {
            'id_task': 0,
            'task_token': 'old_token_123'
        })
        self.assertEqual(response.status_code, 302)

    def test_refresh_token_missing_fields(self):
        """Тест POST refresh_token с отсутствующими полями"""
        self._setup_session()
        response = self.client.post('/refresh_token/', {})
        self.assertEqual(response.status_code, 302)

    def test_refresh_token_invalid_task_id(self):
        """Тест POST refresh_token с невалидным task_id"""
        self._setup_session()
        response = self.client.post('/refresh_token/', {
            'id_task': 'not_a_number',
            'task_token': 'some_token'
        })
        self.assertEqual(response.status_code, 400)

    def test_refresh_token_empty_task_id(self):
        """Тест POST refresh_token с пустым task_id"""
        self._setup_session()
        response = self.client.post('/refresh_token/', {
            'id_task': '',
            'task_token': 'some_token'
        })
        self.assertEqual(response.status_code, 400)

    def test_redirect_to_task_get_unauthenticated(self):
        """Тест GET redirect_to_task без аутентификации"""
        response = self.client.get('/redirect_to_task')
        self.assertEqual(response.status_code, 302)

    def test_redirect_to_task_post_unauthenticated(self):
        """Тест POST redirect_to_task без аутентификации"""
        response = self.client.post('/redirect_to_task', {'id_task': 0})
        self.assertEqual(response.status_code, 302)

    def test_redirect_to_task_post_authenticated(self):
        """Тест POST redirect_to_task с аутентификацией"""
        self._setup_session()
        response = self.client.post('/redirect_to_task', {'id_task': 0})
        # Должно редиректить или вернуть ошибку (т.к. мокируем)
        self.assertEqual(response.status_code, 302)

    def test_redirect_to_task_invalid_task_id(self):
        """Тест POST redirect_to_task с невалидным task_id"""
        self._setup_session()
        response = self.client.post('/redirect_to_task', {'id_task': 'not_a_number'})
        self.assertEqual(response.status_code, 302)

    def test_redirect_to_task_nonexistent_task(self):
        """Тест POST redirect_to_task с несуществующей задачей"""
        self._setup_session()
        response = self.client.post('/redirect_to_task', {'id_task': 999})
        self.assertEqual(response.status_code, 302)

    def test_redirect_to_task_missing_id(self):
        """Тест POST redirect_to_task без id_task"""
        self._setup_session()
        response = self.client.post('/redirect_to_task', {})
        self.assertEqual(response.status_code, 302)
