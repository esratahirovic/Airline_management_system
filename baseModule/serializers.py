from rest_framework import serializers
from django.db import transaction
from .models import Airplane, Flight, Reservation
from django.core.mail import send_mail
import uuid

# Airplane serializer
class AirplaneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Airplane
        fields = "__all__"

# Flight serializer
class FlightSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flight
        fields = "__all__"

    def validate(self, attrs):
        instance = Flight(**attrs)

        if self.instance:
            for f in ["flight_number", "departure", "destination", "departure_time", "arrival_time", "airplane"]:
                if f not in attrs:
                    setattr(instance, f, getattr(self.instance, f))
        instance.clean()
        return attrs


# Reservation serializer
class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = "__all__"
        read_only_fields = ['reservation_code', 'created_at']


    @transaction.atomic
    def create(self, validated_data):
        flight = validated_data["flight"]

        f = Flight.objects.select_for_update().get(pk=flight.pk)
        activate_count = f.reservations.filter(status=True).count()
        if activate_count >= f.airplane.capacity:
            raise serializers.ValidationError("No available seats on this flight.")
        
        code = uuid.uuid4().hex.upper()[:8]
        validated_data["reservation_code"] = code
    
        obj = super().create(validated_data)
        try:
            send_mail(
                subject="Reservation Completed",
                message=f"Your reservation code : {obj.reservation_code} for flight {obj.flight.flight_number}",
                from_email=None,
                recipient_list=[obj.passenger_email],
                fail_silently=True,
            )
        except Exception:
            pass
        return obj


