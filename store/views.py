from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import CheckoutForm, RegisterForm
from .models import CartItem, Category, Order, OrderItem, Product


def _get_cart_data(request):
    """Return list of cart item dicts and total price for authenticated or guest users."""
    items = []
    total = Decimal("0.00")

    if request.user.is_authenticated:
        qs = CartItem.objects.filter(user=request.user).select_related("product")
        for ci in qs:
            subtotal = ci.product.price * ci.quantity
            total += subtotal
            items.append({
                "product": ci.product,
                "quantity": ci.quantity,
                "subtotal": subtotal,
            })
    else:
        session_cart = request.session.get("cart", {})
        if session_cart:
            products = Product.objects.filter(id__in=session_cart.keys())
            product_map = {str(p.id): p for p in products}
            for pid, qty in session_cart.items():
                product = product_map.get(str(pid))
                if product:
                    qty = int(qty)
                    subtotal = product.price * qty
                    total += subtotal
                    items.append({
                        "product": product,
                        "quantity": qty,
                        "subtotal": subtotal,
                    })

    return items, total


def _merge_session_cart_to_user(request, user):
    """Move guest session cart items into database cart upon login."""
    session_cart = request.session.get("cart", {})
    for pid, qty in session_cart.items():
        try:
            product = Product.objects.get(id=int(pid))
        except (Product.DoesNotExist, ValueError):
            continue
        if product.stock <= 0:
            continue
        cart_item, created = CartItem.objects.get_or_create(
            user=user, product=product, defaults={"quantity": 0}
        )
        new_qty = min(cart_item.quantity + int(qty), product.stock)
        cart_item.quantity = max(1, new_qty)
        cart_item.save()
    request.session["cart"] = {}
    request.session.modified = True


def home(request):
    featured_products = Product.objects.filter(is_featured=True).select_related("category")[:8]
    latest_products = Product.objects.select_related("category")[:4]
    categories = Category.objects.all()
    return render(request, "store/home.html", {
        "featured_products": featured_products,
        "latest_products": latest_products,
        "categories": categories,
    })


def product_list(request):
    products = Product.objects.select_related("category").all()
    categories = Category.objects.all()

    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    sort_by = request.GET.get("sort", "").strip()

    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )

    active_category = None
    if category_slug:
        active_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=active_category)

    if sort_by == "price_asc":
        products = products.order_by("price")
    elif sort_by == "price_desc":
        products = products.order_by("-price")
    elif sort_by == "popularity":
        products = products.order_by("-popularity", "-created_at")
    else:
        products = products.order_by("-created_at")

    return render(request, "store/product_list.html", {
        "products": products,
        "categories": categories,
        "active_category": active_category,
        "query": query,
        "sort_by": sort_by,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.select_related("category"), slug=slug)
    related_products = (
        Product.objects.filter(category=product.category)
        .exclude(id=product.id)
        .select_related("category")[:4]
    )
    return render(request, "store/product_detail.html", {
        "product": product,
        "related_products": related_products,
    })


def cart_view(request):
    items, total = _get_cart_data(request)
    return render(request, "store/cart.html", {
        "cart_items": items,
        "cart_total": total,
    })


def add_to_cart(request, product_id):
    if request.method != "POST":
        return redirect("store:product_list")

    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity < 1:
        quantity = 1

    if product.stock <= 0:
        messages.error(request, f"Sorry, {product.name} is currently out of stock.")
        return redirect(request.META.get("HTTP_REFERER", product.get_absolute_url()))

    if request.user.is_authenticated:
        cart_item, created = CartItem.objects.get_or_create(
            user=request.user, product=product, defaults={"quantity": 0}
        )
        new_qty = cart_item.quantity + quantity
        if new_qty > product.stock:
            cart_item.quantity = product.stock
            cart_item.save()
            messages.warning(
                request,
                f"Only {product.stock} unit(s) of {product.name} are available. Cart updated to max stock.",
            )
        else:
            cart_item.quantity = new_qty
            cart_item.save()
            messages.success(request, f"Added {product.name} to your cart!")
    else:
        cart = request.session.get("cart", {})
        pid = str(product.id)
        current_qty = int(cart.get(pid, 0))
        new_qty = current_qty + quantity
        if new_qty > product.stock:
            cart[pid] = product.stock
            messages.warning(
                request,
                f"Only {product.stock} unit(s) of {product.name} are available. Cart updated to max stock.",
            )
        else:
            cart[pid] = new_qty
            messages.success(request, f"Added {product.name} to your cart!")
        request.session["cart"] = cart
        request.session.modified = True

    return redirect(request.META.get("HTTP_REFERER", "store:cart"))


def update_cart(request, product_id):
    if request.method != "POST":
        return redirect("store:cart")

    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity <= 0:
        return remove_from_cart(request, product_id)

    if quantity > product.stock:
        quantity = product.stock
        messages.warning(
            request,
            f"Only {product.stock} unit(s) of {product.name} are available in stock.",
        )

    if request.user.is_authenticated:
        cart_item = CartItem.objects.filter(user=request.user, product=product).first()
        if cart_item:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, f"Updated quantity for {product.name}.")
    else:
        cart = request.session.get("cart", {})
        pid = str(product.id)
        if pid in cart:
            cart[pid] = quantity
            request.session["cart"] = cart
            request.session.modified = True
            messages.success(request, f"Updated quantity for {product.name}.")

    return redirect("store:cart")


def remove_from_cart(request, product_id):
    if request.method != "POST":
        return redirect("store:cart")

    product = get_object_or_404(Product, id=product_id)
    if request.user.is_authenticated:
        CartItem.objects.filter(user=request.user, product=product).delete()
    else:
        cart = request.session.get("cart", {})
        pid = str(product.id)
        if pid in cart:
            del cart[pid]
            request.session["cart"] = cart
            request.session.modified = True

    messages.info(request, f"Removed {product.name} from your cart.")
    return redirect("store:cart")


@login_required
def checkout(request):
    cart_items, cart_total = _get_cart_data(request)
    if not cart_items:
        messages.warning(request, "Your cart is empty. Add products before checking out.")
        return redirect("store:product_list")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # Re-verify stock inside transaction
                    db_items = list(
                        CartItem.objects.filter(user=request.user).select_related("product")
                    )
                    if not db_items:
                        messages.warning(request, "Your cart is empty.")
                        return redirect("store:product_list")

                    order_total = Decimal("0.00")
                    for ci in db_items:
                        product = Product.objects.select_for_update().get(id=ci.product_id)
                        if ci.quantity > product.stock:
                            raise ValueError(
                                f"Not enough stock for {product.name}. Only {product.stock} left."
                            )
                        order_total += product.price * ci.quantity

                    order = form.save(commit=False)
                    order.user = request.user
                    order.total_amount = order_total
                    order.payment_method = "Cash on Delivery (COD)"
                    order.save()

                    for ci in db_items:
                        product = Product.objects.select_for_update().get(id=ci.product_id)
                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            product_name=product.name,
                            price=product.price,
                            quantity=ci.quantity,
                        )
                        product.stock -= ci.quantity
                        product.popularity += ci.quantity
                        product.save()

                    # Clear cart after successful order
                    CartItem.objects.filter(user=request.user).delete()

                messages.success(
                    request, f"Order {order.order_id} placed successfully!"
                )
                return redirect("store:order_confirmation", order_id=order.order_id)
            except ValueError as err:
                messages.error(request, str(err))
                return redirect("store:cart")
    else:
        initial = {
            "full_name": request.user.get_full_name() or request.user.username,
            "email": request.user.email,
        }
        form = CheckoutForm(initial=initial)

    return render(request, "store/checkout.html", {
        "form": form,
        "cart_items": cart_items,
        "cart_total": cart_total,
    })


@login_required
def order_confirmation(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    return render(request, "store/order_confirmation.html", {"order": order})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    return render(request, "store/order_detail.html", {"order": order})


@login_required
def profile(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "store/profile.html", {"orders": orders})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("store:profile")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            _merge_session_cart_to_user(request, user)
            messages.success(request, "Account created successfully! Welcome to ShopEase.")
            return redirect("store:home")
    else:
        form = RegisterForm()

    return render(request, "store/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("store:profile")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            _merge_session_cart_to_user(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            next_url = request.GET.get("next") or "store:home"
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password. Please try again.")

    return render(request, "store/login.html")


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect("store:home")
