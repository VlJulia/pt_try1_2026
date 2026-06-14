from .base import BaseLoginTestCase
import uuid


class AuthenticationTests(BaseLoginTestCase):
    """Тесты для аутентификации - index (login) и register"""

    def test_index_get_request(self):
        """Тест GET запроса на главную страницу"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_index_post_invalid_token(self):
        """Тест POST с невалидным токеном"""
        response = self.client.post('/', {'send_uuid': 'invalid-token-123'})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_index_post_empty_token(self):
        """Тест POST с пустым токеном"""
        response = self.client.post('/', {'send_uuid': ''})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_index_post_missing_token(self):
        """Тест POST без поля send_uuid"""
        response = self.client.post('/', {})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_register_get_request(self):
        """Тест GET запроса на страницу регистрации"""
        response = self.client.get('/register')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')
        self.assertFalse(response.context.get('is_registered', False))

    def test_register_post_empty_username(self):
        """Тест POST регистрации с пустым username"""
        response = self.client.post('/register', {'username': ''})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')

    def test_register_post_missing_username(self):
        """Тест POST регистрации без username"""
        response = self.client.post('/register', {})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')

    def test_register_post_long_username(self):
        """Тест POST регистрации с очень длинным username"""
        long_username = 'a' * 100
        response = self.client.post('/register', {'username': long_username})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')

    def test_register_post_special_characters(self):
        """Тест POST регистрации со специальными символами"""
        response = self.client.post('/register', {'username': '<script>alert()</script>'})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')

    def test_register_post_sql_injection_attempt(self):
        """Тест POST регистрации с попыткой SQL injection"""
        response = self.client.post('/register', {'username': "'; DROP TABLE users; --"})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')
