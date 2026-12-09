# Build the report. The table comes from the data, so it is made first.
.PHONY: all tables clean

all: tables
	latexmk -pdf -outdir=build main.tex

tables:
	python3 tables.py

clean:
	rm -rf build
