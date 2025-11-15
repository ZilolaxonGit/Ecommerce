from django.shortcuts import render, get_object_or_404
from .serializers import *
from rest_framework.generics import ListAPIView, RetrieveAPIView, ListCreateAPIView
from .models import *
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from .pagination import CustomPageNumberPagination
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from django.db.models import Avg
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK, HTTP_400_BAD_REQUEST, HTTP_204_NO_CONTENT, HTTP_201_CREATED
from drf_yasg.utils import swagger_auto_schema
from django.db.models import Sum, Count, Avg, F
from django.utils.timezone import now, timedelta


# Create your views here.

class CategoryListAPIView(ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryDetailAPIView(RetrieveAPIView):
    queryset = Category.objects.all()
    serializer_class = CategoryDetailSerializer
    lookup_field = 'slug'


class ProductListAPIView(ListAPIView):
    serializer_class = ProductSerializer
    pagination_class =  CustomPageNumberPagination
    filter_backends = [filters.SearchFilter, DjangoFilterBackend, filters.OrderingFilter]

    search_fields  = ['name', 'description']
    filterset_fields = {
        'price' : ['gte', 'lte'],
        'category__slug': ['exact'],
    }
    
    ordering_fields = ['price', 'created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        return Product.objects.select_related('category').annotate(avg_rating=Avg('reviews__rating')).order_by('-created_at')


class ProductDetailAPIView(RetrieveAPIView):
    queryset = Product.objects.select_related('category').all()
    serializer_class = ProductDetailSerializer
    lookup_field = 'slug'

class ProductRelatedListAPIView(ListAPIView):
    serializer_class = ProductSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        slug = self.kwargs.get('slug')
        current_product = get_object_or_404(Product, slug=slug)
        queryset = Product.objects.filter(category=current_product.category).exclude(id=current_product.id).order_by('-created_at')
        return queryset
    
class ReviewListCreateAPIView(ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ReviewSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        slug = self.kwargs.get("slug")
        product = get_object_or_404(Product, slug=slug)
        reviews = product.reviews.all()
        return reviews
    
    def perform_create(self, serializer):
        slug = self.kwargs.get('slug')
        product = get_object_or_404(Product, slug=slug)
        if Review.objects.filter(user=self.request.user, product=product.id).exists():
            raise serializer.ValidationError("Siz bu mahsulot uchun review qoldirgansiz")
        serializer.save(product=product, user=self.request.user)

class TopProductsListAPIView(ListAPIView):
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.annotate(avg_rating=Avg('reviews__rating')).filter(avg_rating__isnull=False).order_by('-avg_rating', '-id')
    
class CartListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart = Cart.objects.select_related('user').filter(user=self.request.user)
        serializer = CartSerializer(cart, many=True)
        return Response(data=serializer.data, status=HTTP_200_OK)

class CartCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        request_body=CartSerializer,
        responses={200: CartSerializer}
    )

    def post(self, request):
        serializer = CartSerializer(data=request.data)



        if serializer.is_valid():
            product_id = request.data.get("product")
            quantity = int(request.data.get('quantity', 1))

            if quantity <= 0:
                return Response({'detail': 'Quantity must be positive'}, status=HTTP_400_BAD_REQUEST)

            product = get_object_or_404(Product, id=product_id)
            cart_item, created = Cart.objects.get_or_create(
                user=request.user,
                product=product,
                defaults={
                    'quantity' : quantity
                }
            )
            if not created:
                cart_item.quantity += quantity
                cart_item.save()
            serializer = CartSerializer(cart_item)
            return Response(serializer.data, status=HTTP_201_CREATED)
        return Response({'detail' : 'Invalid Data'}, HTTP_400_BAD_REQUEST)

class CartUpdateView(APIView):
    permission_classes = [IsAuthenticated]
        
    @swagger_auto_schema(
        request_body=CartSerializer,
        responses={200: CartSerializer}
    )

    def patch(self, request):
        product_id = request.data.get("product")
        quantity = request.data.get("quantity")
        cart = get_object_or_404(Cart, user=request.user, product=product_id)
        if quantity <= 0:
            return Response({'detail': 'Quantity must be positive'}, status=HTTP_400_BAD_REQUEST)
        cart.quantity += quantity
        cart.save()
        return Response({"message": "Quantity updated"}, status=HTTP_200_OK)

class CartDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        cart = get_object_or_404(Cart, pk=pk, user=self.request.user)
        cart.delete()
        return Response({'detail' : 'Cart is deleted successfully'}, status=HTTP_204_NO_CONTENT)

class CartClearAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        carts = Cart.objects.filter(user=request.user)
        carts.delete()
        return Response({'detail': "Cart is emptied"}, status=HTTP_204_NO_CONTENT)

class WishlistListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wishlists = Wishlist.objects.filter(user=request.user).select_related("product")
        serializer = WishlistSerializer(wishlists, many=True)
        return Response(serializer.data, status=HTTP_200_OK)

class WishlistCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]


    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        wishlist, created = Wishlist.objects.get_or_create(
            product=product,
            user=request.user
        )
        if not created:
            return Response({'detail' : "Product is already in you wishlist"}, status=HTTP_400_BAD_REQUEST)
        serializer = WishlistSerializer(wishlist)
        return Response(serializer.data, status=HTTP_201_CREATED)

class WishlistDeleteAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        wishlist = get_object_or_404(Wishlist, product=product, user=request.user)
        wishlist.delete()
        return Response({'detail' : 'Product removed from wishlist successfully'}, status=HTTP_204_NO_CONTENT)
    

class AddressViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Address.objects.select_related("user").all()
    serializer_class = AddressSerializer
    lookup_field = 'id'

    def get_queryset(self):
        addresses = Address.objects.filter(user=self.request.user).select_related("user")
        return addresses
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
class CheckoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=OrderSerializer,
        responses={200: OrderSerializer}
    )

    def post(self, request):
        user = request.user
        address_id = request.data.get('address')
        cart_items = Cart.objects.filter(user=request.user)
        total_price = sum(i.product.price * i.quantity for i in cart_items)


        address = Address.objects.filter(user=request.user, id=address_id).first()

        if not address:
            return Response({'detail': f"Address with {address_id} is not available"}, status=HTTP_400_BAD_REQUEST)

        if not cart_items.exists():
            return Response({'detail' : 'Your cart is empty'}, status=HTTP_400_BAD_REQUEST)

        order = Order.objects.create(
            user=user,
            address=address,
            total_price=total_price
        )

        for i in cart_items:
            OrderItem.objects.create(
                product=i.product,
                order=order,
                quantity=i.quantity,
                price=i.product.price
            )
        cart_items.delete()
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=HTTP_201_CREATED)

class OrderListDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk=None):
        if pk:
            order = get_object_or_404(Order, id=pk, user=request.user)
            serializer = OrderSerializer(order)
            return Response(serializer.data, status=HTTP_200_OK)
        
        orders = Order.objects.filter(user=request.user).order_by('-created_at')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data, status=HTTP_200_OK)

class OrderCancelAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk, user=request.user)

        if order.status in ['shipped', 'delivered', 'cancelled']:
            return Response({'detail' : "Your order can't be cancelled"}, status=HTTP_400_BAD_REQUEST)

        order.status = 'cancelled'
        order.save()

        return Response({'detail' : "Your cancelling request is sent"}, status=HTTP_200_OK)

# Admin Views

class AdminProductModelViewSet(ModelViewSet):
    permission_classes  = [IsAdminUser]
    queryset = Product.objects.select_related("category").all()
    serializer_class = ProductSerializer
    lookup_field = 'id' 

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ProductDetailSerializer
        return ProductSerializer
    
class AdminCategoryCreateAPIView(ListCreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class AdminOrderAPIView(ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = Order.objects.order_by('-created_at').all()
    serializer_class = OrderSerializer

class AdminOrderUpdateAPIView(APIView):
    permission_classes = [IsAdminUser]

    @swagger_auto_schema(
        request_body=OrderUpdateStatusSerializer,
        responses={200: OrderUpdateStatusSerializer}
    )
    
    def patch(self, request, pk):
        order = get_object_or_404(Order, id=pk)
        serializer = OrderUpdateStatusSerializer(order, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'detail' : 'Order status is updated successfully'}, status=HTTP_200_OK)
        return Response(serializer.errors, status=HTTP_400_BAD_REQUEST)
    

class AdminStatsAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        total_sales = Order.objects.aggregate(total=Sum('total_price'))['total'] or 0
        total_orders = Order.objects.count()
        average_order_value = total_sales / total_orders if total_orders > 0 else 0

        orders_by_status = Order.objects.values('status').annotate(count=Count('id'))
        orders_status_dict = {status['status']: status['count'] for status in orders_by_status}

        top_products = OrderItem.objects.values('product__id', 'product__name') \
                                        .annotate(quantity_sold=Sum('quantity')) \
                                        .order_by('-quantity_sold')[:5] 

        total_customers = User.objects.filter(orders__isnull=False).distinct().count()
        thirty_days_ago = now() - timedelta(days=30)
        new_customers_30days = User.objects.filter(orders__created_at__gte=thirty_days_ago).distinct().count()

        sales_last_30days = Order.objects.filter(created_at__gte=thirty_days_ago) \
                                         .values(date=F('created_at__date')) \
                                         .annotate(total_sales=Sum('total_price')) \
                                         .order_by('date')

        response = {
            "total_sales": total_sales,
            "total_orders": total_orders,
            "average_order_value": round(average_order_value, 2),
            "orders_by_status": orders_status_dict,
            "top_selling_products": list(top_products),
            "total_customers": total_customers,
            "new_customers_30days": new_customers_30days,
            "sales_last_30days": list(sales_last_30days)
        }

        return Response(response, status=HTTP_200_OK)