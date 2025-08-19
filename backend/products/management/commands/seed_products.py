from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from products.models import Product, ProductImage
from django.core.files.base import ContentFile
import io
import base64

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed sample products for development'

    def handle(self, *args, **options):
        # create or get a test user
        user, created = User.objects.get_or_create(username='seed_user', defaults={'email': 'seed@example.com'})
        if created:
            user.set_password('password')
            user.save()
            self.stdout.write(self.style.SUCCESS('Created seed user'))

        # create some products
        sample = [
            {
                'title': 'Vintage Film Camera',
                'description': 'A classic 35mm camera in excellent condition. Perfect for enthusiasts.',
                'price': '120.00',
                'category': 'electronics',
                'condition': 'like_new',
            },
            {
                'title': 'Classic Leather Jacket',
                'description': 'Timeless style, high-quality leather. Barely worn. Size Medium.',
                'price': '85.00',
                'category': 'fashion',
                'condition': 'used',
            },
            {
                'title': 'Noise-Cancelling Headphones',
                'description': 'Immersive sound experience. Comes with original packaging.',
                'price': '150.00',
                'category': 'electronics',
                'condition': 'like_new',
            },
        ]

        for item in sample:
            p, created = Product.objects.get_or_create(title=item['title'], defaults={
                'description': item['description'],
                'price': item['price'],
                'category': item['category'],
                'condition': item['condition'],
                'seller': user,
            })
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created product: {p.title}'))
                # attach a tiny placeholder image by using base64 1x1 png to avoid file operations
                b64 = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII='
                data = base64.b64decode(b64)
                img_name = f'{p.title.replace(" ", "_")}.png'
                pi = ProductImage.objects.create(product=p)
                pi.image.save(img_name, ContentFile(data), save=True)
            else:
                self.stdout.write(self.style.NOTICE(f'Product already exists: {p.title}'))

        self.stdout.write(self.style.SUCCESS('Seeding complete'))
