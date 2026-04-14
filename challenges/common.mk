SHELL := bash
.SHELLFLAGS := -eu -o pipefail -c
.DELETE_ON_ERROR:
MAKEFLAGS += --warn-undefined-variables
MAKEFLAGS += --no-builtin-rules

SECRET_FLAG    ?= $(shell openssl rand -hex 16)
FLAG_FMT        = ACAP{$(SECRET_FLAG)}
ALICE_PASSWORD ?= $(shell openssl rand -hex 8)
BOB_PASSWORD   ?= $(shell openssl rand -hex 8)
ADMIN_PASSWORD ?= $(shell openssl rand -hex 8)

COMPOSE_FILE ?= docker-compose.yml
CHALLENGE = $(notdir $(CURDIR))
BUILD_GUARD = .acap_build_done

define check_command
	@command -v $(1) >/dev/null 2>&1 || { echo "$(1) is required but not installed"; exit 1; }
endef

check-deps:
	$(call check_command,docker)
	$(call check_command,openssl)

$(BUILD_GUARD): $(COMPOSE_FILE)
	@docker compose build \
		--build-arg SECRET_FLAG="$(FLAG_FMT)" \
		--build-arg ALICE_PASSWORD="$(ALICE_PASSWORD)" \
		--build-arg BOB_PASSWORD="$(BOB_PASSWORD)" \
		--build-arg ADMIN_PASSWORD="$(ADMIN_PASSWORD)"
	@printf 'ALICE_PASSWORD=%s\nBOB_PASSWORD=%s\nADMIN_PASSWORD=%s\n' \
		"$(ALICE_PASSWORD)" "$(BOB_PASSWORD)" "$(ADMIN_PASSWORD)" > .acap_creds
	@docker images "$(shell echo $(CHALLENGE) | tr '[:upper:]' '[:lower:]')*" -q > $(BUILD_GUARD)

build: check-deps $(BUILD_GUARD)

run: build
	@docker compose up --wait

stop:
	@docker compose stop

clean:
	@rm -f $(BUILD_GUARD)

.PHONY: build run stop clean check-deps
