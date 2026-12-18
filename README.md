# ShopEase – Online Shopping Store

**CodeAlpha Full Stack Development Internship – Task 1**

ShopEase is a complete, beginner-friendly E-commerce web application built with **HTML5, CSS3, Vanilla JavaScript, Python, Django, and SQLite**.

## Features
- **Home Page**: Responsive navbar, hero banner with search, featured products, categories, and footer.
- **Product Listing**: Search, filter by category, sort by price/popularity, stock availability badges.
- **Product Details**: Full description, stock status, quantity selector, Add to Cart, and related products.
- **Shopping Cart**: Add, update quantity, remove items, automatic subtotal & total calculation, stock validation, persistent DB cart for logged-in users (guest session cart automatically merges on login).
- **Authentication**: Register, login, logout using Django's secure password hashing, profile page with order history.
- **Checkout & Orders**: Shipping form, order summary, Cash on Delivery (COD), unique Order ID generation, atomic stock reduction, order confirmation, and order history.
- **Django Admin Panel**: Manage categories, products, stock levels, users, and update order status (Pending, Processing, Shipped, Delivered, Cancelled).

## Technology Stack
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla JS), Font Awesome icons
- **Backend**: Python, Django
- **Database**: SQLite

## Setup Instructions (Windows / VS Code)

1. Open the extracted `ShopEase` folder in **VS Code**.
2. Open the terminal (`Ctrl + ~`).
3. Create a virtual environment:
   ```powershell
   python -m venv venv
   ```
4. Activate the virtual environment:
   ```powershell
   venv\Scripts\activate
   ```
5. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
6. Create and apply database migrations:
   ```powershell
   python manage.py makemigrations
   python manage.py migrate
   ```
7. Load the 12 sample products:
   ```powershell
   python manage.py seed_data
   ```
8. Create an admin account:
   ```powershell
   python manage.py createsuperuser
   ```
9. Run the development server:
   ```powershell
   python manage.py runserver
   ```
10. Open your browser:
    - Store: `http://127.0.0.1:8000/`
    - Admin Panel: `http://127.0.0.1:8000/admin/`

## Running Tests
```powershell
python manage.py test
```

## GitHub Upload Instructions
```powershell
git init
git add .
git commit -m "Initial commit: ShopEase Django E-commerce Store"
git branch -M main
git remote add origin https://github.com/<your-username>/shopease-ecommerce.git
git push -u origin main
```

## Deployment Notes
For production deployment (e.g. Render, Railway, or PythonAnywhere):
- Set `DEBUG = False` and configure `ALLOWED_HOSTS` in `config/settings.py`.
- Move `SECRET_KEY` to an environment variable.
- Run `python manage.py collectstatic` and serve static files via WhiteNoise or your web server.
