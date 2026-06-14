from django.test import TestCase, Client
import json


class HomeViewTests(TestCase):
    """Тесты для home view"""

    def setUp(self):
        self.client = Client()

    def test_home_get_default(self):
        """Тест GET home без параметров (по умолчанию employee)"""
        response = self.client.get('/task5/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'task5.html')
        context = response.context
        self.assertIn('files', context)
        self.assertIn('user_type', context)
        self.assertEqual(context['user_type'], 'employee')

    def test_home_get_employee(self):
        """Тест GET home с user_type=employee"""
        response = self.client.get('/task5/?user_type=employee')
        self.assertEqual(response.status_code, 200)
        context = response.context
        self.assertEqual(context['user_type'], 'employee')
        self.assertGreater(len(context['files']), 5)

    def test_home_get_manager(self):
        """Тест GET home с user_type=manager"""
        response = self.client.get('/task5/?user_type=manager')
        self.assertEqual(response.status_code, 200)
        context = response.context
        self.assertEqual(context['user_type'], 'manager')
        self.assertLess(len(context['files']), 9)


class GetFileViewTests(TestCase):
    """Тесты для get_file view"""

    def setUp(self):
        self.client = Client()

    def test_get_file_no_filename(self):
        """Тест GET get_file без параметра file"""
        response = self.client.get('/task5/get_file/')
        self.assertEqual(response.status_code, 404)

    def test_get_file_empty_filename(self):
        """Тест GET get_file с пустым параметром file"""
        response = self.client.get('/task5/get_file/?file=')
        self.assertEqual(response.status_code, 404)

    def test_get_file_unsupported_type(self):
        """Тест GET get_file с неподдерживаемым типом файла"""
        response = self.client.get('/task5/get_file/?file=document.pdf')
        self.assertEqual(response.status_code, 404)

    def test_get_file_nonexistent(self):
        """Тест GET get_file с несуществующим .txt файлом"""
        response = self.client.get('/task5/get_file/?file=nonexistent.txt')
        self.assertEqual(response.status_code, 404)

    def test_get_file_path_traversal(self):
        """Тест GET get_file с попыткой path traversal"""
        response = self.client.get('/task5/get_file/?file=../../../etc/passwd.txt')
        self.assertEqual(response.status_code, 404)


class SendDocumentViewTests(TestCase):
    """Тесты для send_document view"""

    def setUp(self):
        self.client = Client()

    def test_send_document_get_method_not_allowed(self):
        """Тест GET запрос на send_document (не поддерживается)"""
        response = self.client.get('/task5/send_document/')
        self.assertEqual(response.status_code, 405)
        data = json.loads(response.content)
        self.assertFalse(data['success'])

    def test_send_document_post_valid(self):
        """Тест POST send_document с валидными данными"""
        response = self.client.post(
            '/task5/send_document/',
            data=json.dumps({'document_name': 'test.doc'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        self.assertIn('document_id', data)

    def test_send_document_post_empty(self):
        """Тест POST send_document с пустыми данными"""
        response = self.client.post(
            '/task5/send_document/',
            data=json.dumps({}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])

    def test_send_document_post_invalid_json(self):
        """Тест POST send_document с невалидным JSON"""
        response = self.client.post(
            '/task5/send_document/',
            data='invalid json',
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.content)
        self.assertFalse(data['success'])


class GetDocumentCategoriesViewTests(TestCase):
    """Тесты для get_document_categories view"""

    def setUp(self):
        self.client = Client()

    def test_get_categories_get_request(self):
        """Тест GET document_categories"""
        response = self.client.get('/task5/document_categories/')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertIn('categories', data)
        categories = data['categories']
        self.assertGreater(len(categories), 0)

    def test_get_categories_structure(self):
        """Тест структура ответа категорий"""
        response = self.client.get('/task5/document_categories/')
        data = json.loads(response.content)
        categories = data['categories']
        
        for category in categories:
            self.assertIn('id', category)
            self.assertIn('name', category)
            self.assertIn('documents', category)
            self.assertIsInstance(category['documents'], list)

