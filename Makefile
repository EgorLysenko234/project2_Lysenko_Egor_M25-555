
install:
	poetry install

database:
	poetry run database

build:
	poetry build

publish:
	poetry publish --dry-run

package-install:
	poetry run pip install --break-system-packages dist/*.whl

lint:
	poetry run ruff check .
