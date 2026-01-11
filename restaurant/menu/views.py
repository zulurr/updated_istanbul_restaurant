import random

from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.migrations import serializer
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from rest_framework import viewsets, generics
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Count, Sum, Case, When, Value, ExpressionWrapper, F, IntegerField, DecimalField, Max, Avg
from django.shortcuts import render, redirect
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .forms import RatingForm
from .models import Menu, Category, SumDish, SumOrder, Cart, CartItem, Rating

from .serializers import MenuSerializer, CategorySerializer, SumOrderSerializer, AuthSerializer, CartSerializer, \
    CartItemSerializer, CartItemWriteSerializer
from user.models import User
from .serializers import UserSerializer
from user.views import is_staff


def main(request):
    queryset = SumOrder.objects.annotate(sum_by_user=Sum('sum_order')).order_by('-sum_by_user')
    return render(request, 'menu/main.html', context={'queryset':queryset})


def information(request):
    return render(request, 'menu/information.html')

def category(request, category_id):
    dishes = Menu.objects.filter(category_id=category_id)
    return render(request, 'menu/category.html', context={'dishes': dishes})

def dish(request, dish_id):
    dish = Menu.objects.get(id=dish_id)
    if not request.user.is_authenticated:
        return render(request, 'menu/dish.html', context={'dish': dish})

    get_rating = Rating.objects.filter(user=request.user, dish=dish).first()
    if request.method == 'POST':

        form = RatingForm(request.POST, instance=get_rating)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.dish = dish
            rating.user = request.user
            rating.save()
            return redirect('menu:all_dishes')
    else:
        form = RatingForm(instance=get_rating)


    return render(request, 'menu/dish.html', context={'dish': dish, 'form': form})


def random_dish(request):
    count = Menu.objects.all().aggregate(Count('dish_name'))
    c = count.setdefault('dish_name__count')
    number = random.randint(1, c)
    return redirect('menu:dish', dish_id=number)
def top_5(request):
    top = SumDish.objects.values('menu_item_id').annotate(sum_by_dish=Sum('quantity')).order_by('-sum_by_dish')[:5]
    top = list(top)
    print(top)
    t = []
    for i in top:
        t.append(i['menu_item_id'])
    dishes = Menu.objects.filter(id__in=t)
    return render(request, 'menu/top_5.html', context={'dishes': dishes, 'top': top, 't': t})


def all_dishes(request):
    sort_by = request.GET.get('sort', 'pk')
    # res = request.GET
    if sort_by not in ['dish_name', 'price']:
        sort_by = 'pk'
    result_all_dishes = Menu.objects.all().order_by(sort_by)
    average_list = []
    for d in result_all_dishes:
        # count_dish = Rating.objects.filter(dish=d.id).aggregate(Count('id'))
        # total_sum = Rating.objects.filter(dish=d.id).aggregate(Sum('stars'))
        average_rating = Rating.objects.filter(dish=d.id).aggregate(Avg('stars'))
        average_list.append(average_rating['stars__avg'])
    zipped_data = list(zip(result_all_dishes, average_list)) #[('Хайдари', {'stars__avg':5}), ('Суп Бейран', {'stars__avg':5})]

    return render(request, 'menu/all_dishes.html', context={'zipped_data': zipped_data})


#
# def all_orders(request):
#     ord = SumOrder.objects.values('sum_order', 'id', 'created_at_date').annotate(
#         discount=Case(When(sum_order__gt=20000, then=Value(20)),
#                   When(sum_order__gt=10000, then=Value(10)),
#                   default=Value(0))).annotate(sum_order_with_discount=Case(
#                     When(sum_order__gt=20000, then=(ExpressionWrapper(F('sum_order') - F('sum_order') * 0.2, IntegerField()))),
#                         When(sum_order__gt=10000, then=(ExpressionWrapper(F('sum_order') - F('sum_order') * 0.1, IntegerField()))),
#                         default=Value(0)))
#
#
#     return render(request, 'menu/all_orders.html', context={'ord': ord})


def order(request, order_id):
    zakaz = SumDish.objects.filter(order_id=order_id).select_related('menu_item')
    return render(request, 'menu/order.html', context={'zakaz': zakaz})

@user_passes_test(is_staff)
def all_orders(request):
    sort_by = request.GET.get('sort', 'pk')
    if sort_by not in ['created_at_date', 'sum_order']:
        sort_by = 'pk'
    ord = SumOrder.objects.all().order_by(sort_by)
    paginator = Paginator(ord, 5)
    number_page = request.GET.get('page')
    try:
        page_obj = paginator.page(number_page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    return render(request, 'menu/all_orders.html',
                  context={'page_obj': page_obj, 'sort_by':sort_by})



@user_passes_test(is_staff)
def clients_by_sum(request):
    top = SumOrder.objects.values('user_id').annotate(sum_by_user=Sum('sum_order')).order_by('-sum_by_user')
    top = list(top)
    print(top)

    users = User.objects.values('username', 'phone_number', 'id')
    users = list(users)
    for m in top:
        for n in users:
            if m['user_id'] == n['id']:
                m['username'] = n['username']
                m['phone_number'] = n['phone_number']

    return render(request, 'menu/clients_by_sum.html', context={'top': top})

@user_passes_test(is_staff)
def clients_by_quantity(request):
    top = SumOrder.objects.values('user_id').annotate(quantity_by_user=Count('id')).order_by('-quantity_by_user')
    top = list(top)
    print(top)

    users = User.objects.values('username', 'phone_number', 'id')
    users = list(users)
    for m in top:
        for n in users:
            if m['user_id'] == n['id']:
                m['username'] = n['username']
                m['phone_number'] = n['phone_number']
    return render(request, 'menu/clients_by_quantity.html', context={'top': top})

@user_passes_test(is_staff)
def clients_lentil_soup(request):
    top = (SumDish.objects
           .select_related('order__user')
           .filter(menu_item=4)
           .values('order__user__id')  # Группировка по ID пользователя
           .annotate(total_quantity=Sum('quantity'))  # Суммирование поля quantity
           )
    top = list(top)


    new = (SumOrder.objects.prefetch_related('sumdish')
           .select_related('menu_item').filter(sumdish__menu_item=4)
           .values('user')
           .annotate(sum_soup=Sum('sumdish__quantity')))
    new = list(new)


    users = User.objects.values('username', 'phone_number', 'id')
    users = list(users)

    for m in top:
        for n in users:
            if m['order__user__id'] == n['id']:
                m['username'] = n['username']
                m['phone_number'] = n['phone_number']
    return render(request, 'menu/clients_lentil_soup.html', context={'top': top, 'new': new})

#
# def add_cart(request, menu_id): # Добавляет элемент в корзину покупок.
# # request: объект запроса, содержащий данные о текущем запросе пользователя.
# # menu_id: идентификатор блюда, которое пользователь хочет добавить в корзину.
#
#
#     cart = request.session.get('cart', {})
# #  Получает текущую корзину из сессии пользователя (или создает пустую, если корзина не существует).
#     if str(menu_id) in cart:
#         cart[str(menu_id)]['count'] += 1
#         # Проверяет, есть ли уже это блюдо в корзине (по его идентификатору).
#         # Если блюдо уже в корзине, увеличивает его количество (count) на 1.
#     else:
#         item = Menu.objects.get(id=menu_id)
#         cart[menu_id] = {
#             'dish_name': item.dish_name,
#             'price': str(item.price),
#             'count': 1
#         }
#     request.session['cart'] = cart
# # Если блюда нет в корзине, извлекает информацию о нем из базы данных (по menu_id) и
# # добавляет его в корзину с начальным количеством 1.
#
#     return redirect('menu:cart')
#
#
#
#
#
# def cart_view(request): # Отображает содержимое корзины покупок пользователю.
#     # request: объект запроса.
#     cart = request.session.get('cart', {}) # Получает текущую корзину из сессии.
#     total_price = 0
#     # Инициализирует переменную total_price для подсчета общей стоимости всех товаров в корзине.
#
#     for item in cart.values():
#         total_price += float(item['price']) * item['count']
# #  Проходит по всем элементам корзины и вычисляет общую стоимость,
#     #  умножая цену каждого блюда на его количество (count).
#
#     return render(request, 'menu/cart.html', context={'cart': cart, 'total_price': total_price})
# # Возвращает HTML-шаблон (menu/cart.html), передавая в контекст данные о корзине и общей стоимости.
#
#
# def clear_cart(request): # Очищает корзину покупок.
#     if 'cart' in request.session: #  Проверяет, существует ли корзина в сессии пользователя.
#         del request.session['cart'] # Если да, удаляет ее из сессии.
#
#     return redirect('menu:all_dishes')
#
# def add_item_in_cart(request, menu_id):
#     cart = request.session.get('cart', {})
#
#     if str(menu_id) in cart:
#         cart[str(menu_id)]['count'] += 1
#
#
#     request.session['cart'] = cart
#
#     return redirect('menu:cart')
#
# def remove_item_from_cart(request, menu_id):
#     cart = request.session.get('cart', {})
#
#     if str(menu_id) in cart:
#         cart[str(menu_id)]['count'] -= 1
#         if cart[str(menu_id)]['count'] < 1:
#             del cart[str(menu_id)]
#
#
#
#     request.session['cart'] = cart
#
#     return redirect('menu:cart')

class MenuViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.all()
    serializer_class = MenuSerializer # сериалайзер, который запрос queryset будет переделывать в json формат

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class SumOrderViewSet(viewsets.ModelViewSet):
    queryset = SumOrder.objects.all()
    serializer_class = SumOrderSerializer



class TopByPriceViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.order_by('-price')[:10]
    serializer_class = MenuSerializer

class TopByMainCoursesViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.select_related('category_id').filter(category_id=3)
    serializer_class = MenuSerializer

# class UserSumOrderViewSet(viewsets.ModelViewSet):
#     queryset = SumOrder.objects.values('user').annotate(sum_by_user=Sum('sum_order')).order_by('-sum_by_user')
#     serializer_class = UserSumOrderSerializer


class UserViewSet:
    pass

class BreakfastsViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.select_related('category_id').filter(category_id=4)
    serializer_class = MenuSerializer

class SoupsViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.select_related('category_id').filter(category_id=1)
    serializer_class = MenuSerializer

class BeveragesViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.select_related('category_id').filter(category_id=6)
    serializer_class = MenuSerializer

class DessertsViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.select_related('category_id').filter(category_id=5)
    serializer_class = MenuSerializer

class StartersViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.select_related('category_id').filter(category_id=2)
    serializer_class = MenuSerializer

class AuthView(generics.CreateAPIView):
    serializer_class = AuthSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({'token': token.key})



class UpdateUserView(generics.UpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

def add_model_cart(request, menu_id):
    user = request.user
    cart, created = Cart.objects.get_or_create(user=user)
    menu_item = get_object_or_404(Menu, id=menu_id)
    try:
        cart_item = CartItem.objects.get(cart=cart, menu=menu_item)
        cart_item.quantity += 1
        cart_item.save()
    except CartItem.DoesNotExist:
        CartItem.objects.create(menu=menu_item, cart=cart)
    return redirect('menu:cart_view')
def cart_view(request):
    user = request.user
    cart, created = Cart.objects.get_or_create(user=user)
    cart_items = cart.items.all
    return render(request, 'menu/cart.html', {'cart': cart, 'cart_items': cart_items})

def clear_cart(request):
    user = request.user
    try:
        cart = Cart.objects.get(user=user)
        cart.items.all().delete()
    except Cart.DoesNotExist:
        pass
    return redirect('menu:cart_view')

def remove_cart_item(request, menu_id):
    user = request.user
    cart = Cart.objects.get(user=user)
    menu_item = Menu.objects.get(id=menu_id)
    cart_item = CartItem.objects.get(cart=cart, menu=menu_item)
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()
    return redirect('menu:cart_view')


class CartViewSet(viewsets.ModelViewSet):
    serializer_class = CartSerializer
    def get_queryset(self):
        user = self.request.user
        queryset = Cart.objects.filter(user=user)
        return queryset



class CartItemViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return CartItemWriteSerializer
        return CartItemSerializer

    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user)

    def perform_create(self, serializer):
        cart = self.request.user.cart
        serializer.save(cart=cart)

    def perform_update(self, serializer):
        if serializer.instance.cart.user != self.request.user:
            raise PermissionDenied('У вас нет полномочий редактировать данную корзину!')
        serializer.save()

    def perform_destroy(self, instance):
        if instance.cart.user != self.request.user:
            raise PermissionDenied('У вас нет полномочий удалять данную позицию!')
        instance.delete()


def order_completed(request, user_id):
    user = User.objects.get(id=user_id) # id - название поля из таблицы # получили пользователя
    cart = Cart.objects.get(user=user) # получили корзину
    if cart.total_amount == 0:
        return redirect('menu:all_dishes')
    order = SumOrder.objects.create(user=user)  # создали новый заказ
    cart_items = CartItem.objects.filter(cart=cart.id) # получили все позиции, связанные с корзиной
    for item in cart_items:
        SumDish.objects.create(order=order, menu_item=item.menu, quantity=item.quantity)

    sum_dishes = SumDish.objects.filter(order=order.id)
    cart.delete()
    Cart.objects.create(user=user)
    return render(request, 'menu/order_completed.html', {'sum_dishes': sum_dishes, 'order': order})


def repeat_last_order(request, user_id):
    user = User.objects.get(id=user_id)
    cart = Cart.objects.get(user=user)
    last_order = SumOrder.objects.filter(user=user.id).order_by('created_at_date').last()
    last_order_items = SumDish.objects.filter(order=last_order)
    all_cart_items = CartItem.objects.filter(cart=cart.id)
    for i in all_cart_items:
        i.delete()
    for i in last_order_items:
        CartItem.objects.create(quantity=i.quantity, menu=i.menu_item, cart=cart)

    return redirect('menu:cart_view')


# @login_required #представление будет выполнено только в том случае, если пользователь аутентифицирован
# def rate_order(request, order_id):
#     order = get_object_or_404(SumOrder, id=order_id, user=request.user)
#
#     if request.method == 'POST':
#         form = RatingForm(request.POST, instance=order)
#         if form.is_valid():
#             form.save()
#             messages.success(request, 'Оценка успешно сохранена!')
#             return redirect('menu:order', order_id=order.id)
#     else:
#         form = RatingForm(instance=order)
#
#     return render(request, 'menu/rate_order.html', {'form': form, 'order': order})


