from django.shortcuts import render
from rest_framework import viewsets, decorators, response
from django_filters import rest_framework as filters
from .models import Airplane, Flight, Reservation
from .serializers import AirplaneSerializer, FlightSerializer, ReservationSerializer


#Flight filters
class FlightFilter(filters.FilterSet):
    departure = filters.CharFilter(field_name="departure", lookup_expr="icontains")
    destination = filters.CharFilter(field_name="destination", lookup_expr="icontains")
    departure_time = filters.DateFilter(field_name="departure_time", lookup_expr="date")
    arrival_time = filters.DateFilter(field_name="arrival_time", lookup_expr="date")

    class Meta:
        model = Flight
        fields = ['departure', 'destination', 'departure_time', 'arrival_time']

#Airplane viewset
class AirplaneViewSet(viewsets.ModelViewSet):
    queryset = Airplane.objects.all().order_by("id")
    serializer_class = AirplaneSerializer

    @decorators.action(detail=True, methods=['get'], url_path="flights")
    def flights(self, request, pk=None):
        query_set = Flight.objects.filter(airplane_id=pk).order_by("departure_time")
        serializer = FlightSerializer(query_set, many=True)
        return response.Response(serializer.data)
    

#Flight viewset
class FlightViewSet(viewsets.ModelViewSet):
    queryset = Flight.objects.all().order_by("departure_time")
    serializer_class = FlightSerializer
    filterset_class = FlightFilter

    @decorators.action(detail=True, methods=["get"], url_path="reservations")
    def reservations(self, request, pk=None):
        query_set = Reservation.objects.filter(flight_id=pk).order_by("-created_at")
        serializer = ReservationSerializer(query_set, many=True)
        return response.Response(serializer.data)
    

#Reservation viewset
class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all().order_by("-created_at")
    serializer_class = ReservationSerializer
    
