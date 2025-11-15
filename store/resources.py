from import_export import resources
from .models import Product

class ProductResource(resources.ModelResource):
    class Meta:
        model = Product
        fields = (
            'id',
            'name',
            'price',
            'description',
            'category__name',
            'image',
            'slug',
            'created_at',
            'updated_at',
        )
        export_order = (
            'id',
            'name',
            'price',
            'description',
            'category__name',
            'image',
            'slug',
            'created_at',
            'updated_at',
        )