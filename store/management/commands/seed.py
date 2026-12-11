from io import BytesIO
from pathlib import Path
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw
from store.models import Category, Product

# (нэр, үнэ, тайлбар, хямдралын үнэ, өнгө эсвэл зургийн файл)
DATA = {
    'Утас': [
        ('iPhone 17 Pro', 4200000, 'Titanium бүрээс, 3 камер, 256GB, A19 Pro чип.', 0, 'iphone-pro-titanium.jpg'),
        ('iPhone 17 Pro Max', 4800000, 'Том дэлгэц, 3 камер, 512GB, A19 Pro чип.', 4499000, 'iphone-pro-max-silver.jpg'),
        ('iPhone 17', 3200000, 'Ногоон өнгө, 2 камер, 128GB.', 0, 'iphone-green.jpg'),
        ('iPhone 17 цуврал', 3200000, 'Бүх өнгө, бүх загварын цуглуулга.', 2990000, 'iphone-lineup.jpg'),
        ('Samsung Galaxy S25', 2500000, 'Дэлгэц 6.2", 256GB, 12GB RAM, 50MP камер.', 2199000, '#1f3a5f'),
        ('Xiaomi 15', 1800000, 'Дэлгэц 6.36", 256GB, Leica камер.', 1590000, '#0f766e'),
    ],
    'Компьютер': [
        ('MacBook Air M4', 3900000, '13.6" дэлгэц, 16GB RAM, 256GB SSD.', 0, '#475569'),
        ('Lenovo ThinkPad E14', 2700000, '14" дэлгэц, Core i5, 16GB RAM, 512GB SSD.', 2450000, '#111827'),
        ('Apple iMac 24', 4800000, '24" 4.5K дэлгэц, M4 чип.', 0, '#7c3aed'),
    ],
    'Дагалдах хэрэгсэл': [
        ('iPhone Silicone Case', 120000, 'MagSafe-тэй силикон гэр, олон өнгө.', 0, 'iphone-cases.jpg'),
        ('AirPods Pro 3', 790000, 'Дуу тусгаарлагч, цэнэглэх хайрцагтай.', 690000, '#64748b'),
        ('Logitech MX Master 3S', 350000, 'Утасгүй хулгана, 8000 DPI.', 0, '#b91c1c'),
    ],
}


def make_image(text, color):
    img = Image.new('RGB', (600, 400), color)
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, 580, 380], outline='white', width=3)
    d.text((40, 180), text, fill='white')
    buf = BytesIO()
    img.save(buf, 'JPEG')
    return ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = 'Жишээ ангилал, бараа нэмнэ'

    def handle(self, *args, **opts):
        img_dir = Path(__file__).resolve().parents[2] / 'seed_images'
        added = updated = 0
        for cat_name, items in DATA.items():
            cat, _ = Category.objects.get_or_create(name=cat_name)
            for name, price, desc, sale, img in items:
                p = Product.objects.filter(name=name).first()
                is_photo = not img.startswith('#')
                if p and not is_photo:
                    continue
                if not p:
                    p = Product(name=name, price=price, category=cat, description=desc,
                                is_sale=bool(sale), sale_price=sale or 0)
                    added += 1
                else:
                    p.price, p.category, p.description = price, cat, desc
                    p.is_sale, p.sale_price = bool(sale), sale or 0
                    updated += 1
                fname = name.replace(' ', '_') + '.jpg'
                if p.image:
                    p.image.delete(save=False)
                if is_photo:
                    p.image.save(fname, ContentFile((img_dir / img).read_bytes()), save=False)
                else:
                    p.image.save(fname, make_image(name, img), save=False)
                p.save()
        self.stdout.write(self.style.SUCCESS(f'{added} бараа нэмэгдлээ, {updated} шинэчлэгдлээ'))
