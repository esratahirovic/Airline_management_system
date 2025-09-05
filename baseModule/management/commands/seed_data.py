from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random
import string
import secrets

from baseModule.models import Airplane, Flight, Reservation

try:
    from faker import Faker
    fake = Faker()
except Exception:
    fake = None


def gen_unique_code(length: int = 8) -> str:
    """
    Generates unique reservation code for seeder.
    Controls and prevent DB conflicts.
    """
    alphabet = string.ascii_uppercase + string.digits
    for _ in range(40):  
        code = "".join(secrets.choice(alphabet) for _ in range(length))
        if not Reservation.objects.filter(reservation_code=code).exists():
            return code
    
    raise RuntimeError("Benzersiz reservation_code üretilemedi.")

def uniq_tail(existing: set) -> str:
    for _ in range(200):
        t = f"TC-{random.randint(100, 999)}"
        if t not in existing and not Airplane.objects.filter(tail_number=t).exists():
            existing.add(t)
            return t
    raise RuntimeError("tail_number üretilemedi.")

def uniq_flight_no(existing: set) -> str:
    for _ in range(500):
        n = f"TK{random.randint(100, 999)}"
        if n not in existing and not Flight.objects.filter(flight_number=n).exists():
            existing.add(n)
            return n
    raise RuntimeError("flight_number üretilemedi.")

# Time constraint 

def make_non_conflicting_times(base_dt, used_windows, min_hours=2, max_hours=5):
    """
    used_windows: [(dep, arr), ...] list (for same airplane).
    Apply 1hour constraint,returns (dep, arr)
    """
    for _ in range(200):
        dep = base_dt + timedelta(days=random.randint(1, 30), hours=random.randint(0, 18))
        dur = timedelta(hours=random.randint(min_hours, max_hours))
        arr = dep + dur

        
        start = dep - timedelta(hours=1)
        end   = arr + timedelta(hours=1)
        conflict = any(u_dep < end and u_arr > start for (u_dep, u_arr) in used_windows)
        if not conflict:
            used_windows.append((dep, arr))
            return dep, arr
   
    dep = base_dt + timedelta(days=60, hours=random.randint(0, 18))
    arr = dep + timedelta(hours=random.randint(min_hours, max_hours))
    used_windows.append((dep, arr))
    return dep, arr


class Command(BaseCommand):
    help = "Seed database with Airplane, Flight, Reservation test data (with unique reservation_code)."

    def add_arguments(self, parser):
        parser.add_argument("--airplanes", type=int, default=5, help="Oluşturulacak uçak sayısı")
        parser.add_argument("--flights", type=int, default=12, help="Toplam uçuş sayısı")
        parser.add_argument("--max-res-per-flight", type=int, default=40, help="Uçuş başına en fazla rezervasyon denemesi")

    def handle(self, *args, **opts):
        self.stdout.write(self.style.WARNING("Seeding started..."))

        A = opts["airplanes"]
        F = opts["flights"]
        RMAX = opts["max_res_per_flight"] if "max_res_per_flight" in opts else opts["max-res-per-flight"]

        # --- Airplanes ---
        tail_cache = set()
        airplanes = []
        for _ in range(A):
            a = Airplane.objects.create(
                tail_number=uniq_tail(tail_cache),
                model=random.choice(["Airbus A320", "Boeing 737-800", "Embraer E190", "Airbus A321"]),
                capacity=random.randint(120, 220),
                production_year=random.randint(2008, 2023),
                status=True,
            )
            airplanes.append(a)
        self.stdout.write(self.style.SUCCESS(f"{len(airplanes)} airplane created succesfully."))

        # --- Flights ---
        # Uçuşları uçaklara dengeli dağıt
        base_dt = timezone.now()
        flight_no_cache = set()
        flights = []

        # Check time intervals for each plane
        windows_per_plane = {a.id: [] for a in airplanes}

        for i in range(F):
            airplane = airplanes[i % len(airplanes)] 
            dep, arr = make_non_conflicting_times(base_dt, windows_per_plane[airplane.id])

            dep_city = (fake.city() if fake else f"City{random.randint(1,50)}")
            # Çok basit: varış kalkıştan farklı olsun
            dest_city = (fake.city() if fake else f"City{random.randint(51,100)}")
            while dest_city == dep_city:
                dest_city = (fake.city() if fake else f"City{random.randint(51,100)}")

            f = Flight.objects.create(
                flight_number=uniq_flight_no(flight_no_cache),
                departure=dep_city,
                destination=dest_city,
                departure_time=dep,
                arrival_time=arr,
                airplane=airplane,
            )
            flights.append(f)

        self.stdout.write(self.style.SUCCESS(f"{len(flights)} flight created succesfullly."))

        # --- Reservations ---
        total_res = 0
        for fl in flights:
            cap = fl.airplane.capacity
            # about 1/3 on capacity
            want = random.randint(0, max(1, cap // 3))
            want = min(want, RMAX)

            for _ in range(want):
                name = (fake.name() if fake else f"Passenger{random.randint(1,9999)}")
                email = (fake.email() if fake else f"user{random.randint(1,99999)}@example.com")
    
                code = gen_unique_code()

                # Capacity check
                if fl.reservations.filter(status=True).count() >= cap:
                    break

                Reservation.objects.create(
                    passenger_name=name,
                    passenger_email=email,
                    flight=fl,
                    status=True,
                    reservation_code=code, 
                )
                total_res += 1

        self.stdout.write(self.style.SUCCESS(f"{total_res} reservation oluşturuldu."))
        self.stdout.write(self.style.SUCCESS("Seeding completed."))
