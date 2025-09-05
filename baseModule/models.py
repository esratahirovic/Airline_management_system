from django.db import models
from django.core.exceptions import ValidationError
from datetime import timedelta


#airplane model
class Airplane(models.Model):
    tail_number = models.CharField(max_length=10, unique=True)
    model = models.CharField(max_length=50)
    capacity = models.PositiveIntegerField()
    production_year = models.PositiveIntegerField()
    status = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.model} ({self.tail_number})"
    
# flight model
class Flight(models.Model):
    flight_number = models.CharField(max_length=10, unique=True)
    departure = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    airplane = models.ForeignKey(Airplane, on_delete=models.PROTECT, related_name="flights")

    class Meta:
        indexes = [
            models.Index(fields=["airplane", "departure_time"]),
            models.Index(fields=["airplane", "arrival_time"]),
        ]


    def clean(self):
        
        if self.arrival_time <= self.departure_time:
            raise ValidationError("Departure time must be earlier than arrival time")
        
        if not self.airplane_id:
            return
        
        start = self.departure_time - timedelta(hours=1)
        end = self.arrival_time + timedelta(hours=1)

        query_set = Flight.objects.filter(airplane_id = self.airplane_id)
        if self.pk:
            query_set = query_set.exclude(pk=self.pk)

        conflict = query_set.filter(departure_time__lt=end, arrival_time__gt=start).exists()
        if conflict:
            raise ValidationError("Conflict detected.")
        

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
    


    def __str__(self):
        return f"{self.flight_number} from {self.departure} to {self.destination}"
    

#reservation model
class Reservation(models.Model):
    passenger_name = models.CharField(max_length=100)
    passenger_email = models.EmailField()
    reservation_code = models.CharField(max_length=20, unique=True, editable=False)
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name="reservations")
    status = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reservation {self.reservation_code} for {self.passenger_name} on {self.flight}"