from django.contrib.auth.management.commands import createsuperuser
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

from accounts.models import User


class Command(createsuperuser.Command):
    help = 'Create a superuser with custom User model (email-based authentication)'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.UserModel = User

    def add_arguments(self, parser):
        super().add_arguments(parser)
        parser.add_argument(
            '--first_name',
            dest='first_name',
            default='',
            help='Specifies the first name for the superuser.',
        )
        parser.add_argument(
            '--last_name',
            dest='last_name',
            default='',
            help='Specifies the last name for the superuser.',
        )
        parser.add_argument(
            '--age',
            dest='age',
            type=int,
            default=None,
            help='Specifies the age for the superuser.',
        )

    def handle(self, *args, **options):
        email = options.get('email')
        password = options.get('password')
        first_name = options.get('first_name', '')
        last_name = options.get('last_name', '')
        age = options.get('age')
        interactive = options.get('interactive')

        if not email:
            if interactive:
                email = self.get_input_data('Email: ', 'email', None)
            else:
                self.stderr.write(_("Error: --email is required when not using interactive mode."))
                return

        if not password:
            if interactive:
                password = self.get_input_data('Password: ', 'password', None)
                password_confirm = self.get_input_data('Password (again): ', 'password', None)
                if password != password_confirm:
                    self.stderr.write(_("Error: Passwords do not match."))
                    return
            else:
                self.stderr.write(_("Error: --password is required when not using interactive mode."))
                return

        if interactive and not first_name:
            first_name = self.get_input_data('First name (leave blank): ', 'first_name', '')

        if interactive and not last_name:
            last_name = self.get_input_data('Last name (leave blank): ', 'last_name', '')

        if interactive and age is None:
            age_input = self.get_input_data('Age (leave blank): ', 'age', '')
            age = int(age_input) if age_input else None

        try:
            user = User.objects.create_superuser(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                age=age,
            )
            self.stdout.write(self.style.SUCCESS(f'Successfully created superuser: {user.email}'))
        except ValidationError as e:
            self.stderr.write(self.style.ERROR(f'Error creating superuser: {e}'))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f'Error: {e}'))

    def get_input_data(self, prompt, field, default):
        """
        Override to handle custom fields properly
        """
        return input(prompt)
