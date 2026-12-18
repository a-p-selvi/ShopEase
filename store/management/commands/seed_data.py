from decimal import Decimal
from django.core.management.base import BaseCommand
from store.models import Category, Product


class Command(BaseCommand):
    help = "Populate the database with sample categories and 12 products for ShopEase."

    def handle(self, *args, **options):
        categories_data = [
            {
                "name": "Electronics",
                "description": "Smart gadgets, headphones, watches, and daily tech essentials.",
            },
            {
                "name": "Fashion",
                "description": "Trendy apparel, shoes, and everyday wear for men and women.",
            },
            {
                "name": "Home & Kitchen",
                "description": "Modern appliances and essentials to upgrade your living space.",
            },
            {
                "name": "Accessories",
                "description": "Backpacks, sunglasses, wallets, and lifestyle accessories.",
            },
        ]

        cat_map = {}
        for item in categories_data:
            cat, _ = Category.objects.get_or_create(
                name=item["name"],
                defaults={"description": item["description"]},
            )
            cat_map[item["name"]] = cat

        products_data = [
            {
                "category": "Electronics",
                "name": "Wireless Bluetooth Headphones",
                "description": "Over-ear wireless headphones with deep bass, active noise cancellation, and 30-hour battery life.",
                "price": Decimal("2499.00"),
                "stock": 25,
                "image_url": "/static/images/products/headphones.svg",
                "is_featured": True,
                "popularity": 95,
            },
            {
                "category": "Electronics",
                "name": "Smart Fitness Watch Pro",
                "description": "Track heart rate, SpO2, steps, and sleep with a vibrant AMOLED display and 7-day battery.",
                "price": Decimal("3299.00"),
                "stock": 18,
                "image_url": "/static/images/products/smartwatch.svg",
                "is_featured": True,
                "popularity": 88,
            },
            {
                "category": "Electronics",
                "name": "Portable Bluetooth Speaker",
                "description": "Compact waterproof speaker delivering crisp 360-degree sound for indoor and outdoor fun.",
                "price": Decimal("1499.00"),
                "stock": 30,
                "image_url": "/static/images/products/speaker.svg",
                "is_featured": False,
                "popularity": 72,
            },
            {
                "category": "Fashion",
                "name": "Classic Denim Jacket",
                "description": "Timeless slim-fit cotton denim jacket designed for comfort and effortless layering.",
                "price": Decimal("1899.00"),
                "stock": 20,
                "image_url": "/static/images/products/jacket.svg",
                "is_featured": True,
                "popularity": 84,
            },
            {
                "category": "Fashion",
                "name": "Running Sneakers",
                "description": "Lightweight breathable mesh sneakers with cushioned sole support for daily runs and walks.",
                "price": Decimal("2199.00"),
                "stock": 15,
                "image_url": "/static/images/products/sneakers.svg",
                "is_featured": True,
                "popularity": 91,
            },
            {
                "category": "Fashion",
                "name": "Cotton Casual T-Shirt",
                "description": "Soft 100% combed cotton crew-neck t-shirt with a relaxed fit for everyday style.",
                "price": Decimal("599.00"),
                "stock": 50,
                "image_url": "/static/images/products/tshirt.svg",
                "is_featured": False,
                "popularity": 68,
            },
            {
                "category": "Home & Kitchen",
                "name": "Stainless Steel Electric Kettle",
                "description": "Fast-boiling 1.5L cordless electric kettle with auto shut-off and boil-dry protection.",
                "price": Decimal("1199.00"),
                "stock": 22,
                "image_url": "/static/images/products/kettle.svg",
                "is_featured": True,
                "popularity": 79,
            },
            {
                "category": "Home & Kitchen",
                "name": "Ceramic Coffee Mug Set",
                "description": "Set of 4 handcrafted matte ceramic mugs, microwave and dishwasher safe.",
                "price": Decimal("699.00"),
                "stock": 35,
                "image_url": "/static/images/products/mugs.svg",
                "is_featured": False,
                "popularity": 60,
            },
            {
                "category": "Home & Kitchen",
                "name": "Minimalist LED Desk Lamp",
                "description": "Adjustable touch-control desk lamp with 3 color modes and eye-care lighting.",
                "price": Decimal("999.00"),
                "stock": 16,
                "image_url": "/static/images/products/lamp.svg",
                "is_featured": True,
                "popularity": 76,
            },
            {
                "category": "Accessories",
                "name": "Urban Travel Backpack",
                "description": "Water-resistant 30L laptop backpack with padded compartments and ergonomic straps.",
                "price": Decimal("1599.00"),
                "stock": 28,
                "image_url": "/static/images/products/backpack.svg",
                "is_featured": True,
                "popularity": 86,
            },
            {
                "category": "Accessories",
                "name": "Polarized UV Sunglasses",
                "description": "Lightweight matte-frame sunglasses offering 100% UV400 protection and glare reduction.",
                "price": Decimal("899.00"),
                "stock": 40,
                "image_url": "/static/images/products/sunglasses.svg",
                "is_featured": False,
                "popularity": 65,
            },
            {
                "category": "Accessories",
                "name": "Leather Bi-Fold Wallet",
                "description": "Slim genuine leather wallet with RFID protection, 6 card slots, and a coin pocket.",
                "price": Decimal("749.00"),
                "stock": 0,
                "image_url": "/static/images/products/wallet.svg",
                "is_featured": True,
                "popularity": 70,
            },
        ]

        created_count = 0
        for pdata in products_data:
            cat = cat_map[pdata["category"]]
            obj, created = Product.objects.get_or_create(
                name=pdata["name"],
                defaults={
                    "category": cat,
                    "description": pdata["description"],
                    "price": pdata["price"],
                    "stock": pdata["stock"],
                    "image_url": pdata["image_url"],
                    "is_featured": pdata["is_featured"],
                    "popularity": pdata["popularity"],
                },
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete! Categories: {Category.objects.count()}, New products added: {created_count}, Total products: {Product.objects.count()}"
            )
        )
