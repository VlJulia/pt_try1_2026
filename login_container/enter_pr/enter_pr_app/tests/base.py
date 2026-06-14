from django.test import TestCase, Client
import uuid
import os


class BaseLoginTestCase(TestCase):
    """Базовый класс для всех тестов login container"""

    def setUp(self):
        """Инициализация перед каждым тестом"""
        self.client = Client()
        self.valid_uuid = str(uuid.uuid4())
        self.valid_username = f"test_user_{uuid.uuid4().hex[:8]}"
        self.task_uuid_light = str(uuid.uuid4())
        self.task_uuid_second = str(uuid.uuid4())
        self.task_uuid_eight = str(uuid.uuid4())

    def _setup_session(self, user_uuid=None, tasks=None, name=None, user_level=None):
        """Установить данные сессии для аутентифицированного пользователя"""
        if user_uuid is None:
            user_uuid = self.valid_uuid
        if name is None:
            name = self.valid_username
        if user_level is None:
            user_level = 0
        if tasks is None:
            tasks = [
                {"id_task": 0, "task_uuid": self.task_uuid_light},
                {"id_task": 1, "task_uuid": self.task_uuid_second},
                {"id_task": 2, "task_uuid": str(uuid.uuid4())},
                {"id_task": 3, "task_uuid": self.task_uuid_eight},
            ]

        session = self.client.session
        session['user_uuid'] = user_uuid
        session['uuid'] = tasks
        session['name'] = name
        session['user_level'] = user_level
        session.save()

        return {
            'user_uuid': user_uuid,
            'tasks': tasks,
            'name': name,
            'user_level': user_level
        }
