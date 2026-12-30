# Building Grafana and Superset dashboards with AI, from specs.
#
#   make up                          start everything, with the data loaded
#   make check                       check the data matches shared/expected.json
#   make check-specs                 check every dashboard matches a spec
#   make mcp                         connect Claude Code to Superset
#   make incident                    3 minutes of errors on checkout
#   make sql Q="SELECT ..."          run a query as the read-only user
#
#   make superset-export NAME=...    Superset -> dashboards/superset/NAME
#   make superset-import NAME=...    dashboards/superset/NAME -> Superset
#   make superset-delete NAME=...    remove it from Superset, keep the files
#
#   make logs                        follow the logs
#   make down                        stop, keep the data
#   make reset                       stop and delete all data

.PHONY: help up check check-specs mcp incident sql superset-export superset-import superset-delete logs down reset

help:
	@sed -n '3,18p' Makefile | sed 's/^# \{0,1\}//'

up:
	docker compose build seed
	docker compose up -d --wait warehouse stream grafana superset superset-mcp
	@echo
	@echo "Grafana   http://localhost:$${GRAFANA_PORT:-3001}   view without signing in, admin / admin to explore"
	@echo "Superset  http://localhost:$${SUPERSET_PORT:-8088}   admin / admin, or emea / emea-viewer-1 for EMEA only"

check:
	@python3 scripts/check.py

check-specs:
	@python3 scripts/check_specs.py

mcp:
	claude mcp add --transport http superset http://localhost:$${SUPERSET_MCP_PORT:-5008}/mcp

incident:
	@./scripts/incident.sh

sql:
	@docker compose exec -T warehouse psql -U lab_ro -d lab -P pager=off -c "$(Q)"

superset-export superset-import superset-delete:
	@python3 scripts/superset_assets.py $(subst superset-,,$@) $(NAME)

logs:
	docker compose logs -f

down:
	docker compose down

reset:
	docker compose down --volumes
