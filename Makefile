
PYTHON = python3

.PHONY: install run

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(PYTHON) -m jupyter nbconvert --to notebook --execute nfl_model.ipynb --output executed_nfl_model.ipynb
