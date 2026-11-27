from decimal import Decimal, ROUND_HALF_UP
from django.shortcuts import get_object_or_404, redirect, render
from .models import NewsletterSubscriber, Product


def _seed_initial_products():
    """Crea productos iniciales en la base de datos si está vacía."""
    if Product.objects.exists():
        return

    initial_items = [
        {
            'name': 'TENIS adidas GRAND COURT ALPHA',
            'category': 'Originals',
            'price': Decimal('1899.00'),
            'description': 'Tenis elegantes con amortiguación Cloudfoam para la comodidad diaria.',
            'image_url': 'https://assets.adidas.com/images/w_500,f_auto,q_auto/ef54a4e526fa46728eac8f977ad8ef34_9366/TENIS_adidas_GRAND_COURT_ALPHA_Negro_HQ7375_HM10.jpg',
            'featured': True,
        },
        {
            'name': 'Guantes de Entrenamiento',
            'category': 'Accesorios',
            'price': Decimal('649.00'),
            'description': 'Guantes antideslizantes funcionales que se encargan de todo',
            'image_url': 'https://assets.adidas.com/images/h_2000,f_auto,q_auto,fl_lossy,c_fill,g_auto/5d459cb8fb0543f19a32afd000b0e12b_9366/Guantes_de_Entrenamiento_Negro_II5598_01_standard.jpg',
            'featured': True,
        },
        {
            'name': 'Chamarra Deportiva Messi Selección Argentina 26',
            'category': 'Chamarras',
            'price': Decimal('2999.00'),
            'description': 'Chamarra deportiva con estructura de piqué que brinda una sensación suave y cómoda.',
            'image_url': 'https://assets.adidas.com/images/h_2000,f_auto,q_auto,fl_lossy,c_fill,g_auto/899b8f2ee7724ba0a00bd648c5d30767_9366/Chamarra_Deportiva_Messi_Seleccion_Argentina_26_Azul_KG2655_01_laydown.jpg',
            'featured': True,
        },
        {
            'name': 'Balón Trionda Competition Copa Mundial de la FIFA 26™',
            'category': 'Fútbol',
            'price': Decimal('1999.00'),
            'description': 'Un balón de partido que toma prestado su diseño fluido del balón oficial del torneo.',
            'image_url': 'https://assets.adidas.com/images/h_2000,f_auto,q_auto,fl_lossy,c_fill,g_auto/02497fa31ace4fc6910b662ec8d08705_9366/Balon_Trionda_Competition_Copa_Mundial_de_la_FIFA_26tm_Blanco_JD8031_01_03_hover_standard.jpg',
            'featured': True,
        },
    ]
    for item in initial_items:
        Product.objects.create(**item)


def _get_cart_summary(request):
    """Calcula cantidades, subtotal, descuento del 15% y total final."""
    cart = request.session.get('cart', {})
    items = []
    total_qty = 0
    subtotal_amount = Decimal('0.00')

    for prod_id_str, qty in list(cart.items()):
        product = Product.objects.filter(pk=prod_id_str).first()
        if not product or qty <= 0:
            cart.pop(prod_id_str, None)
            continue
        item_subtotal = product.price * qty
        total_qty += qty
        subtotal_amount += item_subtotal
        items.append({
            'product': product,
            'qty': qty,
            'subtotal': item_subtotal,
        })

    request.session['cart'] = cart

    has_club_discount = bool(request.session.get('club_discount', False))
    discount_amount = Decimal('0.00')
    if has_club_discount and subtotal_amount > Decimal('0.00'):
        discount_amount = (subtotal_amount * Decimal('0.15')).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )

    final_total = (subtotal_amount - discount_amount).quantize(
        Decimal('0.01'), rounding=ROUND_HALF_UP
    )

    return items, total_qty, subtotal_amount, has_club_discount, discount_amount, final_total


def home(request):
    """Vista principal con catálogo, filtros por categoría, buscador, descuento y carrito."""
    _seed_initial_products()

    selected_category = request.GET.get('category', 'Todas')
    query = request.GET.get('q', '').strip()

    products = Product.objects.all()
    categories = ['Todas', 'Originals', 'Accesorios', 'Chamarras', 'Fútbol']

    if selected_category and selected_category != 'Todas':
        products = products.filter(category__iexact=selected_category)

    if query:
        products = products.filter(name__icontains=query) | products.filter(description__icontains=query)

    cart_items, cart_count, cart_subtotal, has_club_discount, discount_amount, final_total = _get_cart_summary(request)
    checkout_success = request.session.pop('checkout_success', False)
    club_message = request.session.pop('club_message', None)

    context = {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'query': query,
        'cart_items': cart_items,
        'cart_count': cart_count,
        'cart_subtotal': cart_subtotal,
        'has_club_discount': has_club_discount,
        'discount_amount': discount_amount,
        'cart_total': final_total,
        'checkout_success': checkout_success,
        'club_message': club_message,
    }
    return render(request, 'store/home.html', context)


def subscribe_club(request):
    """Guarda el correo del club y activa el 15% de descuento en la compra."""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        if email and '@' in email and '.' in email.split('@')[-1]:
            NewsletterSubscriber.objects.get_or_create(email=email)
            request.session['club_discount'] = True
            request.session['club_message'] = (
                f'¡Bienvenido al club ({email})! Se aplicó un 15% de descuento en tu compra.'
            )
        else:
            request.session['club_message'] = 'Ingresa un correo electrónico válido para activar el 15%.'
        request.session.modified = True
    return redirect(request.META.get('HTTP_REFERER', 'home'))


def add_to_cart(request, product_id):
    """Agrega un producto al carrito almacenado en la sesión de Django."""
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=product_id)
        cart = request.session.get('cart', {})
        key = str(product.id)
        cart[key] = cart.get(key, 0) + 1
        request.session['cart'] = cart
        request.session.modified = True
    return redirect(request.META.get('HTTP_REFERER', 'home'))


def update_cart(request, product_id, action):
    """Suma, resta o elimina productos de la lista del carrito."""
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        key = str(product_id)
        if key in cart:
            if action == 'inc':
                cart[key] += 1
            elif action == 'dec':
                cart[key] -= 1
                if cart[key] <= 0:
                    del cart[key]
            elif action == 'remove':
                del cart[key]
            request.session['cart'] = cart
            request.session.modified = True
    return redirect(request.META.get('HTTP_REFERER', 'home'))


def checkout(request):
    """Simula la finalización de compra, limpia el carrito y reinicia el descuento."""
    if request.method == 'POST':
        request.session['cart'] = {}
        request.session['club_discount'] = False
        request.session['checkout_success'] = True
        request.session.modified = True
    return redirect('home')