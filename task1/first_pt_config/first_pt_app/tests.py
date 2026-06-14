from django.test import TestCase
import os
from dotenv import load_dotenv


load_dotenv()
correct_ans = os.getenv('FIRST_ANSWER')


class FunctionalTests(TestCase):
    def setUp(self):
        self.correct_answer = correct_ans

    def test_download_task_file(self):
        response = self.client.get('/task1/download/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'image/png')
        self.assertIn('attachment; filename="example_data.png"', response['Content-Disposition'])

    def test_task1_page_loads(self):
        response = self.client.get('/task1/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Задание 1")

    def test_download_file_exists(self):
        response = self.client.get('/task1/download/')
        size = sum(len(chunk) for chunk in response.streaming_content)
        self.assertGreater(size, 0)

    def test_task1_context_data(self):
        response = self.client.get('/task1/')
        self.assertIn('task_title', response.context)
        self.assertIn('tutorial_steps', response.context)
        self.assertEqual(len(response.context['tutorial_steps']), 4)

    def test_invalid_http_method(self):
        response = self.client.delete('/task1/vereficate_answer')
        self.assertEqual(response.status_code, 405)

    def test_download_zip_file(self):
        response = self.client.get('/task1/download_zip/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(response['Content-Type'], ['application/zip', 'application/x-zip-compressed'])
        self.assertIn('attachment; filename=', response['Content-Disposition'])
        self.assertIn('.zip', response['Content-Disposition'])

    def test_download_zip_file_exists(self):
        response = self.client.get('/task1/download_zip/')
        size = sum(len(chunk) for chunk in response.streaming_content)
        self.assertGreater(size, 0)

    def test_download_zip_file_has_correct_format(self):
        response = self.client.get('/task1/download_zip/')
        content = b''.join(response.streaming_content)
        self.assertTrue(content.startswith(b'PK'), "File is not a valid ZIP archive")



