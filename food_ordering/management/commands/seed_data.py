from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from food_ordering.models import Category, Product

User = get_user_model()

SAMPLE_PRODUCTS = [
    {
        'category': {'name_en': 'Burgers', 'name_ar': 'برجر', 'slug': 'burgers'},
        'products': [
            {
                'name_en': 'Classic Beef Burger',
                'name_ar': 'برجر لحم كلاسيك',
                'description_en': 'Juicy beef patty with lettuce, tomato, and special sauce.',
                'description_ar': 'قطعة لحم عصيرة مع خس وطماطم وصلصة خاصة.',
                'price': Decimal('12.99'),
                'image_url': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400&h=300&fit=crop',
            },
            {
                'name_en': 'Chicken Burger',
                'name_ar': 'برجر دجاج',
                'description_en': 'Crispy chicken fillet with mayo and pickles.',
                'description_ar': 'فيليه دجاج مقرمش مع مايونيز ومخلل.',
                'price': Decimal('10.99'),
                'image_url': 'https://images.unsplash.com/photo-1586190848861-99aa4a171e90?w=400&h=300&fit=crop',
            },
        ],
    },
    {
        'category': {'name_en': 'Pizza', 'name_ar': 'بيتزا', 'slug': 'pizza'},
        'products': [
            {
                'name_en': 'Margherita Pizza',
                'name_ar': 'بيتزا مارغريتا',
                'description_en': 'Fresh mozzarella, tomato sauce, and basil.',
                'description_ar': 'موزاريلا طازجة وصلصة طماطم وريحان.',
                'price': Decimal('14.99'),
                'image_url': 'https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=400&h=300&fit=crop',
            },
            {
                'name_en': 'Pepperoni Pizza',
                'name_ar': 'بيتزا بيبروني',
                'description_en': 'Loaded with pepperoni and melted cheese.',
                'description_ar': 'محشوة بالبيبروني والجبن الذائب.',
                'price': Decimal('16.99'),
                'image_url': 'https://images.unsplash.com/photo-1628840042765-356cda07504e?w=400&h=300&fit=crop',
            },
        ],
    },
    {
        'category': {'name_en': 'Drinks', 'name_ar': 'مشروبات', 'slug': 'drinks'},
        'products': [
            {
                'name_en': 'Fresh Orange Juice',
                'name_ar': 'عصير برتقال طازج',
                'description_en': 'Freshly squeezed orange juice.',
                'description_ar': 'عصير برتقال طازج معصور.',
                'price': Decimal('4.99'),
                'image_url': 'https://images.unsplash.com/photo-1613478223719-2ab802602423?w=400&h=300&fit=crop',
            },
            {
                'name_en': 'Iced Coffee',
                'name_ar': 'قهوة مثلجة',
                'description_en': 'Cold brew coffee with ice.',
                'description_ar': 'قهوة باردة مع ثلج.',
                'price': Decimal('5.49'),
                'image_url': 'https://images.unsplash.com/photo-1517487881594-2787fef5ebf7?w=400&h=300&fit=crop',
            },
        ],
    },
    {
        'category': {'name_en': 'Desserts', 'name_ar': 'حلويات', 'slug': 'desserts'},
        'products': [
            {
                'name_en': 'Chocolate Cake',
                'name_ar': 'كيك شوكولاتة',
                'description_en': 'Rich chocolate layer cake.',
                'description_ar': 'كيك طبقات غني بالشوكولاتة.',
                'price': Decimal('7.99'),
                'image_url': 'https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=400&h=300&fit=crop',
            },
            {
                'name_en': 'Ice Cream Sundae',
                'name_ar': 'آيس كريم سندي',
                'description_en': 'Vanilla ice cream with chocolate syrup.',
                'description_ar': 'آيس كريم فانيليا مع شراب الشوكولاتة.',
                'price': Decimal('6.49'),
                'image_url': 'https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=400&h=300&fit=crop',
            },
        ],
    },
]


class Command(BaseCommand):
    help = 'Seed sample categories, products, and demo users'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        for group in SAMPLE_PRODUCTS:
            cat_data = group['category']
            category, _ = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={'name_en': cat_data['name_en'], 'name_ar': cat_data['name_ar']},
            )
            for pdata in group['products']:
                Product.objects.update_or_create(
                    name_en=pdata['name_en'],
                    category=category,
                    defaults={**pdata, 'category': category},
                )

        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@foodhub.com',
                password='admin123',
            )
            self.stdout.write(self.style.SUCCESS('Admin user: admin / admin123'))

        if not User.objects.filter(username='customer').exists():
            User.objects.create_user(
                username='customer',
                email='customer@foodhub.com',
                password='customer123',
            )
            self.stdout.write(self.style.SUCCESS('Customer user: customer / customer123'))

        self.stdout.write(self.style.SUCCESS('Seed complete!'))
