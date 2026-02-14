.PHONY: venv install run-db stop-db migrate makemigrations superuser run test shell

run-db:
	cd storage && docker compose up -d

stop-db:
	cd storage && docker compose down

install:
	cd back && pip install -r requirements.txt

makemigrations:
	cd back && python manage.py makemigrations

migrate:
	cd back && python manage.py migrate

superuser:
	cd back && python manage.py createsuperuser

run:
	cd back && python manage.py runserver

shell:
	cd back && python manage.py shell

test:
	cd back && python manage.py test
