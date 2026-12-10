from decimal import Decimal

from rest_framework import serializers

from .models import Producto


class ProductoSerializer(serializers.ModelSerializer):
    precio = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('0.01'),
    )
    stock = serializers.IntegerField(min_value=0)

    class Meta:
        model = Producto
        fields = ('id', 'nombre', 'categoria', 'precio', 'stock')
