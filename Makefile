# ARA 535 — Leitura
.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara535 demo

grafico:
	./bin/ara535 grafico assets/grafico.svg

serve:
	./bin/ara535 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara535 grafico /tmp/grafico-535.svg
	diff assets/grafico.svg /tmp/grafico-535.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
