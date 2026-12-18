from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from .models import Category, Product


class ShopEaseBasicTests(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name="Electronics", description="Gadgets")
        self.product = Product.objects.create(
            category=self.cat,
            name="Test Headphones",
            description="Great sound",
            price=Decimal("999.00"),
            stock=5,
            is_featured=True,
        )

    def test_home_page_loads(self):
        res = self.client.get(reverse("store:home"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "ShopEase")

    def test_product_list_and_search(self):
        res = self.client.get(reverse("store:product_list"), {"q": "Headphones"})
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Test Headphones")

    def test_add_to_cart_guest(self):
        res = self.client.post(
            reverse("store:add_to_cart", args=[self.product.id]),
            {"quantity": 2},
            follow=True,
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(self.client.session["cart"][str(self.product.id)], 2)
