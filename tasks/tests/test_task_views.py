from datetime import datetime

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Tag, Task

HOME_URL = reverse("tasks:task-list")
CREATE_URL = reverse("tasks:task-create")


class TaskViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.tag = Tag.objects.create(name="shop")
        cls.deadline = timezone.make_aware(datetime(2030, 4, 19, 18, 30))
        cls.task = Task.objects.create(
            content="Buy 3 carrots",
            deadline=cls.deadline,
        )
        cls.task.tags.add(cls.tag)
        cls.toggle_url = reverse(
            "tasks:task-toggle-status", args=[cls.task.pk]
        )

    def test_home_page_shows_all_task_details(self) -> None:
        response = self.client.get("/")

        self.assertTemplateUsed(response, "tasks/task_list.html")
        for text in (
            "Buy 3 carrots",
            "Not done",
            "Created:",
            "Deadline: April 19, 2030, 6:30 p.m.",
            "shop",
            "Complete",
            CREATE_URL,
            reverse("tasks:task-update", args=[self.task.pk]),
            reverse("tasks:task-delete", args=[self.task.pk]),
        ):
            with self.subTest(text=text):
                self.assertContains(response, text)

    def test_deadline_is_hidden_when_it_is_not_set(self) -> None:
        Task.objects.update(deadline=None)

        self.assertNotContains(self.client.get(HOME_URL), "Deadline:")

    def test_button_completes_task_and_undoes_it(self) -> None:
        for is_done, button in ((True, "Undo"), (False, "Complete")):
            with self.subTest(is_done=is_done):
                response = self.client.post(self.toggle_url, follow=True)
                self.task.refresh_from_db()

                self.assertRedirects(response, HOME_URL)
                self.assertEqual(self.task.is_done, is_done)
                self.assertContains(response, f">{button}</button>")

    def test_opening_toggle_link_does_not_change_task(self) -> None:
        response = self.client.get(self.toggle_url)
        self.task.refresh_from_db()

        self.assertEqual(response.status_code, 405)
        self.assertFalse(self.task.is_done)

    def test_toggle_without_csrf_token_is_rejected(self) -> None:
        response = Client(enforce_csrf_checks=True).post(self.toggle_url)
        self.task.refresh_from_db()

        self.assertEqual(response.status_code, 403)
        self.assertFalse(self.task.is_done)

    def test_create_task_with_deadline_and_tags(self) -> None:
        response = self.client.post(
            CREATE_URL,
            {
                "content": "Clean windows",
                "deadline": "2030-04-19T18:30",
                "tags": [self.tag.pk],
            },
        )
        task = Task.objects.get(content="Clean windows")

        self.assertRedirects(response, HOME_URL)
        self.assertEqual(task.deadline, self.deadline)
        self.assertEqual(list(task.tags.all()), [self.tag])
        self.assertFalse(task.is_done)

    def test_deadline_and_tags_are_optional(self) -> None:
        self.client.post(CREATE_URL, {"content": "Complete project"})
        task = Task.objects.get(content="Complete project")

        self.assertIsNone(task.deadline)
        self.assertEqual(task.tags.count(), 0)

    def test_task_without_content_is_not_created(self) -> None:
        response = self.client.post(CREATE_URL, {"content": " "})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Task.objects.count(), 1)

    def test_update_form_shows_saved_deadline_and_can_clear_it(self) -> None:
        url = reverse("tasks:task-update", args=[self.task.pk])
        self.assertContains(self.client.get(url), 'value="2030-04-19T18:30"')

        self.client.post(url, {"content": "Buy 5 carrots"})
        self.task.refresh_from_db()
        self.assertEqual(self.task.content, "Buy 5 carrots")
        self.assertIsNone(self.task.deadline)

    def test_task_is_deleted_only_after_confirmation(self) -> None:
        url = reverse("tasks:task-delete", args=[self.task.pk])

        self.assertContains(self.client.get(url), "Are you sure")
        self.assertTrue(Task.objects.exists())

        self.assertRedirects(self.client.post(url), HOME_URL)
        self.assertFalse(Task.objects.exists())
        self.assertTrue(Tag.objects.exists())

    def test_html_in_content_is_escaped(self) -> None:
        Task.objects.create(content="<script>alert(1)</script>")

        self.assertNotContains(self.client.get(HOME_URL), "<script>")

    def test_number_of_queries_does_not_depend_on_tasks(self) -> None:
        for number in range(10):
            Task.objects.create(content=f"Task {number}").tags.add(self.tag)

        with self.assertNumQueries(2):
            self.client.get(HOME_URL)
