.PHONY: setup all twin single variants freecad openscad renders bundle clean help

PYTHON ?= python3

help:
	@echo "FireWorksStabilization — Programmable Artifact Restoration"
	@echo ""
	@echo "  make setup     Create .venv and install Build123d/trimesh/shapely"
	@echo "  make all       Rebuild all STEP, STL, Bambu .3mf, and FreeCAD .FCStd files"
	@echo "  make twin      Rebuild only the flagship Bridged Twin-Rib files"
	@echo "  make freecad   Rebuild only the parametric FreeCAD (.FCStd) project"
	@echo "  make openscad  Verify OpenSCAD customizer and export STL"
	@echo "  make renders   Regenerate Blender Cycles .blend scenes and 1600x1200 PNGs"
	@echo "  make bundle    Build all CAD/print artifacts + dist/ release ZIP"
	@echo "  make clean     Remove all gitignored generated artifacts"

setup:
	$(PYTHON) -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements-cad.txt

all:
	$(PYTHON) scripts/build_all.py

twin:
	$(PYTHON) scripts/build_all.py --only twin

single:
	$(PYTHON) scripts/build_all.py --only single

variants:
	$(PYTHON) scripts/build_all.py --only variants

freecad:
	$(PYTHON) scripts/build_all.py --only freecad

openscad:
	$(PYTHON) scripts/build_all.py --only openscad

renders:
	$(PYTHON) scripts/build_all.py --only renders

bundle:
	$(PYTHON) scripts/build_all.py --bundle

clean:
	rm -rf dist/
	find print cad renders -type f \( -name '*.stl' -o -name '*.step' -o -name '*.stp' -o -name '*.3mf' -o -name '*.FCStd' -o -name '*.FCBak' -o -name '*.blend' -o -name '*.blend1' -o -name '*.png' \) -delete
