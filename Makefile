.PHONY: sync migrate makemigrations superuser runserver worker check test test-regression seed-demo seed-sample dev

sync:
	uv sync

makemigrations:
	uv run python manage.py makemigrations

migrate:
	uv run python manage.py migrate

superuser:
	uv run python manage.py createsuperuser

runserver:
	uv run python manage.py runserver

worker:
	uv run celery -A reportforge worker -Q ingestion,mapping,generation,qa_checks,exports -l info

check:
	uv run python manage.py check

test:
	uv run python manage.py test

test-regression:
	./scripts/regression_test.sh

seed-demo:
	uv run python manage.py shell -c "from apps.accounts.models import Organization, Membership, User; u=User.objects.get(username='admin'); org,_=Organization.objects.get_or_create(slug='demo-cro', defaults={'name':'Demo CRO'}); Membership.objects.get_or_create(organization=org, user=u, defaults={'role':'admin','is_active':True}); print('Demo org ready: demo-cro')"

seed-sample:
	uv run python manage.py seed_sample_data --username admin --org-slug demo-cro

dev: sync migrate check runserver
