# Airline Management System (Backend/Django DRF)

This project is a Django Rest Framework based Airline Management System, developed on Ubuntu 22.04.2 LTS.
It implements CRUD operations for Airplane, Flight and Reservation models, with special business rules, filtering, seeding, and Postman collection support.
## 1. Development Timeline 

1.1 Project Setup

    Installed Django and DRF.

    Created airlineProject (main project) and baseModule (application).

    Updated settings.py:

        Added rest_framework and django_filters to INSTALLED_APPS.

        Configured basic REST_FRAMEWORK settings.

1.2 Model Design

    Airplane model: 

        tail_number (string), model (string), capacity (integer), production_year (integer), status (boolean).

    Flight model:

        flight_number (string), departure (string), destination (string), departure_time (datetime), arrival_time (datetime)

        ForeignKey relationship to Airplane (related_name="flights").

        clean() rules:

            arrival_time must be later than departure_time.

            No flight conflicts for the same airplane within ±1 hour.

    Reservation model:

        passenger_name (string), passenger_email (string), reservation_code (string, unique, automatically created), status (boolean), created_at (datetime)

        ForeignKey relationship to Flight (related_name="reservations").


1.3 Serializers

    AirplaneSerializer, FlightSerializer, ReservationSerializer.

    FlightSerializer calls clean() to trigger business rules.

    ReservationSerializer:

        Checks flight capacity before booking.

        Generates unique reservation_code.

        Sends confirmation email to the passenger after a successful booking.

            Uses Django's built-in send_mail() function.

            Email backend is set to console for development.

1.4 ViewSets & Filters

    Created AirplaneViewSet, FlightViewSet, ReservationViewSet.

    Special actions:

        /airplanes/{id}/flights/

        /flights/{id}/reservations/

    FlightFilter for departure/destination and departure/arrival dates.

1.5 URL Routing

    DRF DefaultRouter used for automatic endpoint registration.

    All endpoints end with / (due to APPEND_SLASH=True).

1.6 Postman Collection

    Defined baseUrl in environment variables.

    Added CRUD endpoints and special actions for all models.

1.7 Seeder (Management Command)

    Implemented python manage.py seed_data to:

        Generate random Airplanes, Flights, and Reservations.

        Respect capacity and ±1 hour conflict rules.

        Generate unique reservation codes inside the seeder.

    Integrated faker for realistic names and cities.

## 2. Installation & Run

### Create virtual environment
python -m venv venv

source venv/bin/activate  

### Install dependencies
pip install django djangorestframework django-filter faker

### Create Project & App
django-admin startproject airlineProject

python3 manage.py startapp baseModule

### Apply migrations
python manage.py makemigrations

python manage.py migrate

### Start development server
python manage.py runserver

### Installation & Run (setting.py)
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

DEFAULT_FROM_EMAIL = "reservation@airline.com"


![alt text](email_check.png)

## 3. Usage
3.1 Seeder

python manage.py seed_data


3.2 API Endpoints

    Airplanes

        GET /api/airplanes/

        POST /api/airplanes/

        GET /api/airplanes/{id}/

        PATCH /api/airplanes/{id}/

        DELETE /api/airplanes/{id}/

        GET /api/airplanes/{id}/flights/

    Flights

        GET /api/flights/

        POST /api/flights/

        GET /api/flights/{id}/

        PATCH /api/flights/{id}/

        GET /api/flights/{id}/reservations/

        DELETE /api/flights/{id}/

    Reservations

        GET /api/reservations/

        POST /api/reservations/

        GET /api/reservations/{id}/

        PATCH /api/reservations/{id}/


## 4. Postman

4.1 Import the provided Postman Collection file: 

    AirplaneManagementSystem.postman_collection.json

4.2 Import the Environment file: 

    ams.postman_environment.json

4.3 Check that the following environment variables are set:

    - base => http://localhost:8000/api
    - airplane => {{base}}/airplanes/
    - flight => {{base}}/flights/
    - reservation => {{base}}/reservations/

4.4 Use the variables in requests instead of hardcoding URLs, to make switching environments easier.











