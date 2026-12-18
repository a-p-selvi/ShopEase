from .models import Category, CartItem


def cart_and_categories(request):
    categories = Category.objects.all()
    cart_count = 0

    if request.user.is_authenticated:
        cart_count = sum(
            item.quantity for item in CartItem.objects.filter(user=request.user)
        )
    else:
        session_cart = request.session.get("cart", {})
        cart_count = sum(int(qty) for qty in session_cart.values())

    return {
        "nav_categories": categories,
        "cart_count": cart_count,
    }
