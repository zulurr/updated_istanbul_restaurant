from django.contrib import admin
from .models import Menu, SumOrder, SumDish, Category, CartItem, Cart


class SumDishInline(admin.TabularInline):
    model = SumDish
    extra = 1  # Количество пустых форм для добавления новых блюд


class SumOrderAdmin(admin.ModelAdmin):
    inlines = [SumDishInline]

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name_category',) # Показывать название
    search_fields = ('name_category',) # Поиск по названию
    ordering = ('name_category',) # Сортировка по умолчанию

@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    list_display = ('dish_name', 'price', 'category_id') # Показывать ключевые поля
    list_filter = ('category_id', 'price') # Фильтр по категории и цене
    search_fields = ('dish_name', 'dish_description') # Поиск по названию и описанию
    ordering = ('price', ) # Сортировка по цене по умолчанию
    list_editable = ('price', ) # Разрешить редактирование цены прямо в списке


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_id',)
    search_fields = ('user_id',)
    ordering = ('user_id',)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('quantity', 'id', 'cart_id', 'menu_id')
    search_fields = ('id',)
    ordering = ('quantity',)
# admin.site.register(Menu)
# admin.site.register(Category)
admin.site.register(SumOrder, SumOrderAdmin)
# admin.site.register(Cart)
# admin.site.register(CartItem)
