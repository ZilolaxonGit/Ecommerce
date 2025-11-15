from django.core.management.base import BaseCommand, CommandError
from faker import Faker
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = "Creates test users"

    def add_arguments(self, parser):
        parser.add_argument("count", type=int, help="Count of users")

    def handle(self, *args, **options):
        fake = Faker()
        count = options['count']
        users = []
        for _ in range(count):
            user = User(
                    username=fake.user_name(),
                    first_name=fake.first_name(),
                    email=fake.email(),
                )
            user.set_password(fake.password(length=8))
            user.save()
        self.stdout.write(
            self.style.SUCCESS(f"Successfully created {options['count']} users")
        )