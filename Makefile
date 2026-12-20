.PHONY: install test demo clean

install:
	python -m pip install -e .

test:
	python -m unittest discover -s tests -v

demo:
	python -m bizqa generate --output data/demo --customers 1000 --invoices 25000 --seed 42
	python -m bizqa run --input data/demo/raw --ground-truth data/demo/ground_truth --output data/output --rules config/quality_rules.json --schema sql/schema.sql
	python -m bizqa verify-audit --audit data/output/audit.jsonl

clean:
	python -c "from pathlib import Path; import shutil; [shutil.rmtree(p, ignore_errors=True) for p in [Path('data/demo'), Path('data/output'), Path('build'), Path('dist')]]"

