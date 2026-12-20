COMPOSE = docker compose -f lab/compose.yaml
MONITOR = docker compose -f monitoring/compose.yaml

.PHONY: address-check lab-build lab-up lab-down lab-status connectivity compliance
address-check:
	python3 lab/topology/check-addresses.py

lab/.local/vpn-psk:
	@mkdir -p lab/.local
	@umask 077; python3 -c 'import secrets; print(secrets.token_hex(32))' > "$@"

lab-build:
	$(COMPOSE) build

lab-up: address-check lab/.local/vpn-psk
	$(COMPOSE) up -d --no-build

lab-down:
	$(COMPOSE) down

lab-status:
	$(COMPOSE) ps -a

connectivity:
	sh tests/connectivity/check.sh

compliance:
	sh tests/compliance/check.sh

.PHONY: unit monitor-up monitor-down monitor-collect
unit:
	python3 -m unittest discover -s automation/python
	python3 -m unittest discover -s monitoring

monitor-up:
	mkdir -p lab/.local/telemetry
	$(MONITOR) up -d

monitor-down:
	$(MONITOR) down

monitor-collect:
	python3 monitoring/collect.py

.PHONY: benchmark
benchmark:
	python3 tests/failover/run.py --confirm-local-faults

.PHONY: terraform-check
terraform-check:
	terraform fmt -check -recursive azure
	terraform -chdir=azure init -backend=false -input=false
	terraform -chdir=azure validate
	terraform -chdir=azure test

.PHONY: benchmark-chart evidence-check
benchmark-chart:
	python3 evidence/benchmarks/chart.py

evidence-check:
	python3 -m unittest discover -s tests/failover

.PHONY: site-docs site-data preview-site test-site
site-docs:
	mkdir -p site/docs/evidence/benchmarks site/docs/evidence/screenshots
	cp -R documentation architecture site/docs/
	cp evidence/benchmarks/README.md site/docs/evidence/benchmarks/README.md
	cp evidence/benchmarks/trial-details.json evidence/benchmarks/primary-failover.png site/docs/evidence/benchmarks/
	cp evidence/screenshots/grafana-local.png site/docs/evidence/screenshots/
	mkdir -p site/docs/lab/topology site/docs/automation/recovery
	cp lab/README.md site/docs/lab/
	cp lab/topology/design-constants.yaml site/docs/lab/topology/
	cp automation/recovery/README.md site/docs/automation/recovery/
	cp -R evidence/incident-reports site/docs/evidence/

site-data:
	cp evidence/benchmarks/results.json evidence/benchmarks/results.csv site/data/

preview-site: site-data site-docs
	python3 -m http.server 8000 --bind 127.0.0.1 --directory site

test-site:
	node --test tests/site/evidence.test.cjs
