"""Create demo accounts + sample requests for screenshots/testing.

Usage:  python manage.py seed_demo

All demo accounts use the password  Demo@12345  (local development only).
"""
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from accounts.models import (
    ROLE_ADMIN,
    ROLE_LECTURER,
    ROLE_NAMES,
    ROLE_STUDENT,
    CustomUser,
)
from internships.models import InternshipRequest

PASSWORD = "Demo@12345"


class Command(BaseCommand):
    help = "Create demo Student / Lecturer / Admin accounts and sample requests."

    def handle(self, *args, **options):
        for name in ROLE_NAMES:
            Group.objects.get_or_create(name=name)

        students = [
            ("student1", "240702403770", "Twal Tar Lynn", "Digital Technology"),
            ("student2", "240702403653", "Phyu Myat Thadar", "Digital Technology"),
        ]
        student_objs = []
        for username, sid, full_name, faculty in students:
            first, last = full_name.rsplit(" ", 1)
            user, created = CustomUser.objects.get_or_create(
                username=username,
                defaults={
                    "email": f"{username}@example.com",
                    "student_id": sid,
                    "faculty": faculty,
                    "first_name": first,
                    "last_name": last,
                },
            )
            if created:
                user.set_password(PASSWORD)
                user.save()
            user.groups.add(Group.objects.get(name=ROLE_STUDENT))
            student_objs.append(user)

        lecturer, created = CustomUser.objects.get_or_create(
            username="lecturer1",
            defaults={
                "email": "lecturer1@example.com",
                "faculty": "Digital Technology",
                "first_name": "Demo",
                "last_name": "Lecturer",
            },
        )
        if created:
            lecturer.set_password(PASSWORD)
            lecturer.save()
        lecturer.groups.add(Group.objects.get(name=ROLE_LECTURER))

        admin_user = CustomUser.objects.filter(username="admin1").first()
        if admin_user is None:
            admin_user = CustomUser.objects.create_superuser(
                "admin1", "admin1@example.com", PASSWORD
            )
        admin_user.groups.add(Group.objects.get(name=ROLE_ADMIN))

        if not InternshipRequest.objects.exists():
            InternshipRequest.objects.create(
                student=student_objs[0],
                company_name="Bangkok Tech Co., Ltd.",
                position="Backend Developer Intern",
            )
            InternshipRequest.objects.create(
                student=student_objs[1],
                company_name="Siam Data Labs",
                position="Data Analyst Intern",
            )

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write(
            "Accounts: student1, student2, lecturer1, admin1  |  password: "
            + PASSWORD
        )
