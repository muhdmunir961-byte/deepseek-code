.PHONY: test versions platform dashboard clean

test:
	python3 -m unittest discover -s tests -v

versions:
	python3 cli.py --versions

platform:
	python3 cli.py --platform

dashboard:
	python3 cli.py --export-dashboard exports/dashboard.html

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
