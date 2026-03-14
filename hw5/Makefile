.PHONY: install makemigrations migrate superuser run shell test up down test-docker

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

up:
	docker compose up --build

down:
	docker compose down

test-docker:
	docker compose exec app python manage.py test