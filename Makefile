.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara794 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara794 demo

grafico:
	./bin/ara794 grafico assets/grafico.svg

serve:
	./bin/ara794 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara794 grafico /tmp/ara794-grafico-check.svg
	diff assets/grafico.svg /tmp/ara794-grafico-check.svg
	./bin/ara794 demo > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
