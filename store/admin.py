from django.contrib import admin
from .models import *
from import_export.admin import ImportExportModelAdmin
from .resources import *
# Register your models here.

admin.site.register(Category)
admin.site.register(Review)
admin.site.register(Cart)
admin.site.register(Wishlist)
admin.site.register(Address)
admin.site.register(Order)
admin.site.register(OrderItem)


@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    resource_class = ProductResource