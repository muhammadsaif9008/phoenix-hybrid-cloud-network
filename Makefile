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
