from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

from user.models import User


class Menu(models.Model):
    dish_name = models.CharField(max_length=50)
    dish_description = models.TextField()
    price = models.DecimalField(max_digits=7, decimal_places=2)
    category_id = models.ForeignKey('Category', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='images/', blank=True)


    def __str__(self):
        return self.dish_name

    class Meta:
        verbose_name = 'Меню'
        verbose_name_plural = 'Меню'

class Category(models.Model):
    name_category = models.CharField(max_length=40)

    def __str__(self):
        return self.name_category

    class Meta:
        verbose_name = 'Категории'
        verbose_name_plural = 'Категории'

class SumOrder(models.Model):
    created_at_date = models.DateField(auto_now=True)
    created_at_time = models.TimeField(auto_now=True)
    sum_order = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    user = models.ForeignKey(User, related_name='users', on_delete=models.CASCADE)
    # rating = models.IntegerField(null=True, blank=True, choices=[
    #     (1, '1 звезда'),
    #     (2, '2 звезды'),
    #     (3, '3 звезды'),
    #     (4, '4 звезды'),
    #     (5, '5 звезд'),
    # ])

    def __str__(self):
        return f"Order {self.id}"
    def __str__(self):
        return f'{self.created_at_date}'

    class Meta:
        verbose_name = 'Сумма заказа'
        verbose_name_plural = 'Сумма заказа'


class SumDish(models.Model):
    order = models.ForeignKey(SumOrder, related_name='sumdish', on_delete=models.CASCADE)
    menu_item = models.ForeignKey(Menu, related_name='sumdish', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    total_sum = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def save(self, *args, **kwargs):
        self.total_sum = self.quantity * self.menu_item.price
        super().save(*args, **kwargs)
        self.update_sum_order()

    def delete(self, *args, **kwargs):
        order_sum = self.total_sum
        super().delete(*args, **kwargs)
        self.update_sum_order(-order_sum*2)


    def update_sum_order(self, adj=0):
        order = self.order
        current_sum = order.sum_order
        new_sum = current_sum + self.total_sum + adj
        order.sum_order = new_sum
        order.save()


    def __str__(self):
        return f'Заказ № {self.order.id}'



class Cart(models.Model):

    class Meta:
        verbose_name = 'Корзина'
        verbose_name_plural = 'Корзины'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')

    def __str__(self):
        return f'Корзина пользователя {self.user.username} и суммой {self.total_amount}'

    @property
    def total_amount(self):
        return sum([item.total_amount for item in self.items.all()])


class CartItem(models.Model):

    class Meta:
        verbose_name = 'Позиция корзины'
        verbose_name_plural = 'Позиции корзин'

    quantity = models.PositiveIntegerField(default=1)
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name='cart_items')
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')

    def __str__(self):
        return f'{self.total_amount}'

    @property
    def total_amount(self):
        return self.quantity * self.menu.price


class Rating(models.Model):
    stars = models.IntegerField(
        validators=[
            MinValueValidator(1, message="Рейтинг не может быть меньше 1"),
            MaxValueValidator(5, message="Рейтинг не может быть больше 5")
        ],
        verbose_name="Рейтинг"
    )
    created_at_date = models.DateTimeField(auto_now_add=True)
    dish = models.ForeignKey(Menu, on_delete=models.SET_NULL, null=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    class Meta:
        unique_together = ('user', 'dish')
