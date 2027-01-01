CAMPUS LOST AND FOUND PORTAL - STARTER PROJECT

1. Install Python 3.11 or newer.
2. Open this folder in VS Code.
3. Open Terminal and run:
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python manage.py makemigrations
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
4. Open http://127.0.0.1:8000/

Create the Django apps' migration files on first setup:
   python manage.py makemigrations accounts items claims reports

Admin:
- Visit /admin/ and log in with the superuser created above.
- Add verification questions under Verification Questions.
- Admin login on the portal requires a staff/superuser account.
- Create staff accounts in /admin/ by editing a user and enabling Staff status.

Important:
- This is a starter implementation. AI question generation, automated email/SMS notifications,
  reliable fuzzy item matching, answer scoring, and production security are not yet integrated.
- The current match check is intentionally simple (same item name OR category) and should be
  improved before real deployment.
- QR codes are generated for found items; the administrator scans them to open the record.
