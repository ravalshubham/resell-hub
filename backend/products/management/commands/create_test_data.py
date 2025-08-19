from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from products.models import Product

class Command(BaseCommand):
    help = 'Create test user and sample product'

    def handle(self, *args, **options):
        User = get_user_model()
        user, created = User.objects.get_or_create(username='testuser', defaults={'email': 'test@example.com'})
        user.set_password('testpass123')
        user.save()
        self.stdout.write(f'user_created {created}')

        if not Product.objects.filter(title='Sample Product').exists():
            Product.objects.create(seller=user, title='Sample Product', description='A sample product for testing', price='19.99', category='fashion', condition='used')
            self.stdout.write('sample product created')
        else:
            self.stdout.write('sample product exists')
