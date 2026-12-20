from django.test import TestCase
from django.urls import reverse

from tasks.models import Tag, Task

TAGS_URL = reverse("tasks:tag-list")


class TagViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.tag = Tag.objects.create(name="home")
        cls.update_url = reverse("tasks:tag-update", args=[cls.tag.pk])
        cls.delete_url = reverse("tasks:tag-delete", args=[cls.tag.pk])

    def test_tag_list_shows_names_and_links(self) -> None:
        response = self.client.get("/tags/")

        self.assertTemplateUsed(response, "tasks/tag_list.html")
        for text in (
            "home",
            self.update_url,
            self.delete_url,
            reverse("tasks:tag-create"),
        ):
            with self.subTest(text=text):
                self.assertContains(response, text)

    def test_create_update_and_delete_tag(self) -> None:
        create_url = reverse("tasks:tag-create")
        self.assertRedirects(
            self.client.post(create_url, {"name": "work"}), TAGS_URL
        )
        self.assertRedirects(
            self.client.post(self.update_url, {"name": "garden"}), TAGS_URL
        )
        self.assertEqual(
            list(Tag.objects.values_list("name", flat=True)),
            ["garden", "work"],
        )

        self.client.get(self.delete_url)
        self.assertEqual(Tag.objects.count(), 2)
        self.assertRedirects(self.client.post(self.delete_url), TAGS_URL)
        self.assertEqual(Tag.objects.get().name, "work")

    def test_duplicated_tag_is_rejected(self) -> None:
        response = self.client.post(
            reverse("tasks:tag-create"), {"name": "home"}
        )

        self.assertContains(response, "already exists")
        self.assertEqual(Tag.objects.count(), 1)


class LayoutTests(TestCase):
    def test_every_page_has_sidebar_and_security_policy(self) -> None:
        tag = Tag.objects.create(name="home")
        task = Task.objects.create(content="Clean windows")
        urls = [
            reverse(f"tasks:{model}-{page}", args=args)
            for model, pk in (("task", task.pk), ("tag", tag.pk))
            for page, args in (
                ("list", []),
                ("create", []),
                ("update", [pk]),
                ("delete", [pk]),
            )
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                policy = response.headers["Content-Security-Policy"]

                self.assertTemplateUsed(response, "includes/sidebar.html")
                self.assertContains(response, 'href="/"')
                self.assertContains(response, 'href="/tags/"')
                self.assertIn("script-src 'self';", policy)
                self.assertNotIn("unsafe", policy)
