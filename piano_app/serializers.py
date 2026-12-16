from rest_framework import serializers

from .models import DetalleVenta, Piano, Venta


class PianoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Piano
        fields = '__all__'

    def validate_Marca(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('La marca no puede estar vacía.')
        return value

    def validate_Modelo(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('El modelo no puede estar vacío.')
        return value

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError('El precio debe ser un entero mayor que 0.')
        return value


class VentaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venta
        fields = '__all__'
        read_only_fields = ('fecha_venta',)
        extra_kwargs = {'usuario': {'required': False}}

    def validate_total(self, value):
        if value < 0:
            raise serializers.ValidationError('El total debe ser mayor o igual a 0.')
        return value


class DetalleVentaSerializer(serializers.ModelSerializer):
    class Meta:
        model = DetalleVenta
        fields = '__all__'
        read_only_fields = ('subtotal',)

    def validate_cantidad(self, value):
        if value < 1:
            raise serializers.ValidationError('La cantidad debe ser al menos 1.')
        return value

    def validate_piano(self, value):
        if value.precio <= 0:
            raise serializers.ValidationError(
                'El piano debe tener un precio mayor que 0 para calcular el subtotal.'
            )
        return value

    def create(self, validated_data):
        validated_data['subtotal'] = (
            validated_data['piano'].precio * validated_data['cantidad']
        )
        return super().create(validated_data)

    def update(self, instance, validated_data):
        piano = validated_data.get('piano', instance.piano)
        cantidad = validated_data.get('cantidad', instance.cantidad)
        validated_data['subtotal'] = piano.precio * cantidad
        return super().update(instance, validated_data)