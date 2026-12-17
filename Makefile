FREECAD_CMD ?= /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd
FC_HOME ?= /tmp/freecad_lantern_home

.PHONY: all parts test-kit previews clean

all: parts previews

parts:
	@mkdir -p $(FC_HOME)
	FREECAD_USER_HOME=$(FC_HOME) HOME=$(FC_HOME) $(FREECAD_CMD) cad/build_all.py

test-kit:
	@mkdir -p $(FC_HOME)
	FREECAD_USER_HOME=$(FC_HOME) HOME=$(FC_HOME) $(FREECAD_CMD) cad/build_all.py --only fit_test_kit

previews:
	@mkdir -p $(FC_HOME)
	FREECAD_USER_HOME=$(FC_HOME) HOME=$(FC_HOME) $(FREECAD_CMD) cad/render_previews.py

clean:
	rm -rf exports/step/* exports/stl/* exports/fcstd/* docs/previews/*
