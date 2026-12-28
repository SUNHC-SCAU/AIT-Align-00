PYTHON ?= python3
export PYTHONPATH := software

.PHONY: test demo benchmark calibrate cad diagrams

test:
	$(PYTHON) -m pytest -q

demo:
	$(PYTHON) -m aitalign demo --out results

benchmark:
	$(PYTHON) -m aitalign benchmark --out results --save-images

calibrate:
	$(PYTHON) -m aitalign calibrate --out results/calibration.json

cad:
	$(PYTHON) mechanical/cad/build_cad.py

diagrams:
	$(PYTHON) mechanical/cad/draw_target.py
	$(PYTHON) electronics/schematic/draw_system.py
