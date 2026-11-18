import getpass
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from apps.users.models import UserProfile

User = get_user_model()


class Command(BaseCommand):
    help = "Securely creates an administrative account (admin, superuser, or moderator). No hardcoded credentials."

    def add_arguments(self, parser):
        parser.add_argument("--email", type=str, help="Administrator email address")
        parser.add_argument("--username", type=str, help="Administrator username")
        parser.add_argument("--password", type=str, help="Administrator password (optional, prompted securely if omitted)")
        parser.add_argument(
            "--role",
            type=str,
            default="admin",
            choices=["admin", "superuser", "moderator"],
            help="Administrative role (admin, superuser, or moderator)",
        )

    def handle(self, *args, **options):
        email = options.get("email")
        username = options.get("username")
        password = options.get("password")
        role = options.get("role", "admin")

        if not email:
            email = input("Administrator Email: ").strip()
        if not username:
            username = input("Administrator Username: ").strip()

        if not email or not username:
            raise CommandError("Both --email and --username are required.")

        email = email.lower()

        if User.objects.filter(email=email).exists():
            raise CommandError(f"User with email '{email}' already exists.")
        if User.objects.filter(username=username).exists():
            raise CommandError(f"User with username '{username}' already exists.")

        if not password:
            password = getpass.getpass("Administrator Password: ")
            password_confirm = getpass.getpass("Confirm Administrator Password: ")
            if password != password_confirm:
                raise CommandError("Passwords do not match.")

        if len(password) < 8:
            raise CommandError("Password must be at least 8 characters long.")

        is_superuser = role == "superuser"
        admin_user = User.objects.create_user(
            email=email,
            username=username,
            password=password,
            role=role,
            is_staff=True,
            is_superuser=is_superuser,
            is_verified=True,
            is_active=True,
        )

        UserProfile.objects.get_or_create(
            user=admin_user,
            defaults={"full_name": f"{role.capitalize()} Operator"},
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully created {role.upper()} account for '{email}' (Username: {username})."
            )
        )
