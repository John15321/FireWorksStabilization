.PHONY: setup all monolith freecad openscad renders bundle test clean help

PYTHON ?= python3

help:
	@echo "FireWorksStabilization: Programmable Artifact Restoration"
	@echo ""
	@echo "  make setup     Create .venv and install Build123d/trimesh/shapely"
	@echo "  make all       Rebuild Bio-Organic Monolith STEP, STL, .3mf, and FreeCAD .FCStd"
	@echo "  make monolith  Rebuild only Build123d STEP, STL, and Bambu P2S .3mf plates"
	@echo "  make freecad   Rebuild parametric FreeCAD (.FCStd) project"
	@echo "  make openscad  Verify OpenSCAD customizer and export watertight STL"
	@echo "  make renders   Regenerate Blender Cycles .blend scenes and 1600x1200 PNGs"
	@echo "  make bundle    Build all artifacts + dist/ release ZIP and MakerWorld upload kit"
	@echo "  make test      Run deliverable contract and MakerWorld hygiene tests"
	@echo "  make clean     Remove all gitignored generated artifacts"

setup:
	$(PYTHON) -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements-cad.txt

all:
	$(PYTHON) scripts/build_all.py

monolith:
	$(PYTHON) scripts/build_all.py --only monolith

freecad:
	$(PYTHON) scripts/build_all.py --only freecad

openscad:
	$(PYTHON) scripts/build_all.py --only openscad

renders:
	$(PYTHON) scripts/build_all.py --only renders

bundle:
	$(PYTHON) scripts/build_all.py --bundle

test:
	"$$($(PYTHON) -c 'import sys; sys.path.insert(0, "scripts"); import build_all; print(build_all.find_cad_python())')" -m unittest discover -s tests -v

clean:
	rm -rf dist/
	find print cad renders -type f \( -name '*.stl' -o -name '*.step' -o -name '*.stp' -o -name '*.3mf' -o -name '*.FCStd' -o -name '*.FCBak' -o -name '*.blend' -o -name '*.blend1' -o -name '*.png' \) -delete
