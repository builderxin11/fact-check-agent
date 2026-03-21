.PHONY: build-FactCheckerFunction

build-FactCheckerFunction:
	python3 -m pip install -r requirements.txt \
		--platform manylinux2014_x86_64 \
		--platform manylinux_2_17_x86_64 \
		--platform manylinux_2_28_x86_64 \
		--platform linux_x86_64 \
		--only-binary=:all: \
		--implementation cp \
		--python-version 3.13 \
		--target "$(ARTIFACTS_DIR)/" \
		--upgrade
	cp -r src/fact_checker "$(ARTIFACTS_DIR)/fact_checker"
