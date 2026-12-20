from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from tasks.models import Tag, Task


class ModelTests(TestCase):
    def test_model_names(self) -> None:
        self.assertEqual(str(Task(content="Buy milk")), "Buy milk")
        self.assertEqual(str(Tag(name="shop")), "shop")

    def test_tasks_are_ordered_from_not_done_and_newest(self) -> None:
        now = timezone.now()
        for content, is_done, days_ago in (
            ("old done", True, 3),
            ("old not done", False, 4),
            ("new done", True, 1),
            ("new not done", False, 2),
        ):
            task = Task.objects.create(content=content, is_done=is_done)
            Task.objects.filter(pk=task.pk).update(
                created_at=now - timedelta(days=days_ago)
            )

        self.assertEqual(
            [task.content for task in Task.objects.all()],
            ["new not done", "old not done", "new done", "old done"],
        )

    def test_deleting_tag_keeps_its_tasks(self) -> None:
        task = Task.objects.create(content="Buy milk")
        tag = Tag.objects.create(name="shop")
        task.tags.add(tag)
        tag.delete()

        self.assertTrue(Task.objects.filter(pk=task.pk).exists())
        self.assertEqual(task.tags.count(), 0)
