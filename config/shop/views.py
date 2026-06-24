from django.shortcuts import render

# Create your views here.
# views.py
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction

from .models import Wishlist, WishlistItem, Cart, CartItem
from .serializers import WishlistSerializer

class WishlistViewSet(viewsets.ModelViewSet):
    queryset = Wishlist.objects.all()
    serializer_class = WishlistSerializer

    @action(detail=True, methods=["post"])
    def move_to_cart(self, request, pk=None):
        wishlist = self.get_object()
        item_id = request.data.get("item_id")

        try:
            item = WishlistItem.objects.select_for_update().get(
                id=item_id,
                wishlist=wishlist
            )
        except WishlistItem.DoesNotExist:
            return Response({"error": "Item not found"}, status=404)

        with transaction.atomic():
            cart, _ = Cart.objects.get_or_create(user=wishlist.user)

            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=item.product,
                defaults={"quantity": 1}
            )

            if not created:
                cart_item.quantity += 1
                cart_item.save()

            item.delete()

        return Response({"message": "Item moved to cart successfully"})