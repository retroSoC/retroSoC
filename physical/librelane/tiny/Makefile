LIBRELANE_IO_PROFILE ?= default
ifneq ($(LIBRELANE_IO_PROFILE),default)
ifneq ($(LIBRELANE_IO_PROFILE),camera)
$(error LIBRELANE_IO_PROFILE must be default or camera)
endif
endif

LIBRELANE_FLOW_ROOT         := $(ROOT_PATH)/physical/librelane/tiny
LIBRELANE_RUN_ROOT          := $(VARIANT_ROOT)/physical/librelane/tiny/$(if $(filter camera,$(LIBRELANE_IO_PROFILE)),chip-camera,chip)
LIBRELANE_INPUT_DIR         := $(LIBRELANE_RUN_ROOT)/input
LIBRELANE_RTL               := $(LIBRELANE_INPUT_DIR)/retrosoc_tiny_asic_sources.sv
LIBRELANE_SDC               := $(LIBRELANE_INPUT_DIR)/retrosoc_tiny_chip.sdc
LIBRELANE_BONDPAD_GDS       := $(LIBRELANE_INPUT_DIR)/bondpad_70x70.gds
LIBRELANE_BONDPAD_LEF       := $(ROOT_PATH)/physical/librelane/bondpad/bondpad_70x70.lef
LIBRELANE_CONFIG            := $(LIBRELANE_RUN_ROOT)/config.json
LIBRELANE_LOG               := $(LIBRELANE_RUN_ROOT)/librelane.log
LIBRELANE_RESULT            := $(LIBRELANE_RUN_ROOT)/result.json
LIBRELANE_SYNTH_LOG         := $(LIBRELANE_RUN_ROOT)/librelane-synthesis.log
LIBRELANE_SYNTH_RESULT      := $(LIBRELANE_RUN_ROOT)/result-synthesis.json
LIBRELANE_NOATTR_RESULT     := $(LIBRELANE_RUN_ROOT)/netlist-noattr.json
LIBRELANE_SYNTH_NETLIST     = $(LIBRELANE_RUN_ROOT)/runs/$(LIBRELANE_RUN_TAG)/06-yosys-synthesis/retrosoc_tiny_asic.nl.v
LIBRELANE_META_RESULT       := $(META_DIR)/librelane-chip$(if $(filter camera,$(LIBRELANE_IO_PROFILE)),-camera).json
LIBRELANE_META_SYNTH_RESULT := $(META_DIR)/librelane-chip$(if $(filter camera,$(LIBRELANE_IO_PROFILE)),-camera)-synthesis.json
LIBRELANE_DOCTOR_RESULT     := $(META_DIR)/librelane-chip$(if $(filter camera,$(LIBRELANE_IO_PROFILE)),-camera)-doctor.json
LIBRELANE_FINAL_DIR         := $(LIBRELANE_RUN_ROOT)/final
LIBRELANE_ARCHIVE           := $(LIBRELANE_RUN_ROOT)/retrosoc-tiny-ihp130-chip.tar.gz
LIBRELANE_RUN_TAG           ?= current
LIBRELANE_PDK_ROOT          := $(ROOT_PATH)/physical/pdk/IHP-Open-PDK
LIBRELANE_PDK               := ihp-sg13g2
LIBRELANE_SCL               := sg13g2_stdcell
LIBRELANE_PAD               := sg13g2_io
LIBRELANE_KLAYOUT_PATH      := $(LIBRELANE_PDK_ROOT)/$(LIBRELANE_PDK)/libs.tech/klayout
LIBRELANE_BONDPAD_SCRIPT    := $(LIBRELANE_PDK_ROOT)/$(LIBRELANE_PDK)/libs.tech/klayout/tech/scripts/bondpad.py
LIBRELANE_PDN               := $(LIBRELANE_FLOW_ROOT)/pdn_cfg.tcl
LIBRELANE_SRAM_VH           := $(LIBRELANE_FLOW_ROOT)/sram_blackboxes.vh
LIBRELANE_STA_REPORT_LIMIT  := $(LIBRELANE_FLOW_ROOT)/sta_report_limit.tcl
LIBRELANE_CLOCK_DOMAINS     := $(RTL_PATH)/integration/clock_reset_domains.json
LIBRELANE_PIN_MAP           := $(RTL_PATH)/pin_map/pin_map.json
LIBRELANE_TRACKED_RTL       := $(shell git -C $(ROOT_PATH) ls-files \
	'rtl/**/*.sv' 'rtl/**/*.svh' 'rtl/**/*.v' 'rtl/**/*.vh')

LIBRELANE_NETGEN_HOME ?=
ifneq ($(strip $(LIBRELANE_NETGEN_HOME)),)
export PATH := $(abspath $(LIBRELANE_NETGEN_HOME))/bin:$(PATH)
endif

LIBRELANE_SOURCE_PYTHON ?= /usr/bin/python3
LIBRELANE_PYTHON        ?= python3
LIBRELANE_COMMAND       := $(LIBRELANE_PYTHON) -m librelane
# LibreLane 3.0.5 has four mid-PnR instances and expands 1000 paths per group.
# Skip all four redundant analyses; final multi-corner RCX STA remains mandatory.
LIBRELANE_MID_PNR_SKIP ?= \
	--skip OpenROAD.STAMidPNR \
	--skip OpenROAD.STAMidPNR-1 \
	--skip OpenROAD.STAMidPNR-2 \
	--skip OpenROAD.STAMidPNR-3

ifneq ($(filter librelane-input librelane-doctor librelane-manifest librelane-chip \
	librelane-openroad librelane-klayout librelane-package,$(MAKECMDGOALS)),)
FLOW_PYTHON := $(LIBRELANE_SOURCE_PYTHON)
endif

LIBRELANE_FEATURE_ARGS := \
	$(if $(filter YES,$(HAVE_PLL)),--have-pll) \
	$(if $(filter YES,$(HAVE_SRAM_IF)),--have-sram-if) \
	$(if $(filter YES,$(HAVE_SRAM_MACRO)),--have-sram-macro) \
	$(if $(filter YES,$(HAVE_SVA)),--have-sva)

LIBRELANE_CONFIG_DEPS := $(LIBRELANE_RTL) $(LIBRELANE_SDC) \
	$(LIBRELANE_PDN) $(LIBRELANE_SRAM_VH) \
	$(LIBRELANE_STA_REPORT_LIMIT) $(LIBRELANE_BONDPAD_GDS) $(LIBRELANE_BONDPAD_LEF) \
	$(LIBRELANE_FLOW_ROOT)/scripts/generate_chip_config.py

.PHONY: librelane-check-pdk librelane-input librelane-doctor librelane-chip \
	librelane-openroad librelane-klayout librelane-package

librelane-check-pdk:
	@test '$(PDK)' = IHP130 || { \
		echo 'physical/librelane/tiny currently implements only PDK=IHP130' >&2; exit 2; }
	@test '$(HAVE_PLL)' = NO || { \
		echo 'the IHP130 LibreLane flow has no qualified crystal PAD' >&2; exit 2; }

$(LIBRELANE_RTL): $(FILELIST_STAMP) $(LIBRELANE_TRACKED_RTL) \
		$(ROOT_PATH)/physical/smoke/syn/tools/export_soc_sources.py | librelane-check-pdk
	@mkdir -p $(@D)
	$(FLOW_PYTHON) $(ROOT_PATH)/physical/smoke/syn/tools/export_soc_sources.py sv \
		--output-dir $(@D) --soc TINY --pdk IHP130 --simu $(SIMU) \
		--jtag-idcode $(JTAG_IDCODE) \
		--ext-clk-hz $(EXT_CLK_HZ) --aud-clk-hz $(AUD_CLK_HZ) \
		--clint-timebase-hz $(CLINT_TIMEBASE_HZ) \
		--source-filelist-dir $(GENERATED_FL_DIR) \
		--librelane-safe \
		$(LIBRELANE_FEATURE_ARGS)

$(LIBRELANE_SDC): $(LIBRELANE_FLOW_ROOT)/scripts/generate_sdc.py \
		$(LIBRELANE_CLOCK_DOMAINS) $(LIBRELANE_PIN_MAP) | librelane-check-pdk
	@mkdir -p $(@D)
	$(FLOW_PYTHON) $(LIBRELANE_FLOW_ROOT)/scripts/generate_sdc.py \
		--domains $(LIBRELANE_CLOCK_DOMAINS) --pin-map $(LIBRELANE_PIN_MAP) \
		--ext-clk-hz $(EXT_CLK_HZ) --io-profile $(LIBRELANE_IO_PROFILE) --output $@

$(LIBRELANE_BONDPAD_GDS): $(LIBRELANE_BONDPAD_SCRIPT) | librelane-check-pdk
	@mkdir -p $(@D)
	KLAYOUT_PATH=$(LIBRELANE_KLAYOUT_PATH) klayout -n sg13g2 -zz \
		-r $(LIBRELANE_BONDPAD_SCRIPT) -rd diameter=70.0 -rd shape=square \
		-rd output=$@
	@test -s $@

$(LIBRELANE_CONFIG): $(LIBRELANE_CONFIG_DEPS)
	$(FLOW_PYTHON) $(LIBRELANE_FLOW_ROOT)/scripts/generate_chip_config.py \
		--pin-map $(LIBRELANE_PIN_MAP) --rtl $(LIBRELANE_RTL) --sdc $(LIBRELANE_SDC) \
		--pdn $(LIBRELANE_PDN) --bondpad-gds $(LIBRELANE_BONDPAD_GDS) \
		--bondpad-lef $(LIBRELANE_BONDPAD_LEF) --sram-vh $(LIBRELANE_SRAM_VH) \
		--ext-clk-hz $(EXT_CLK_HZ) --io-profile $(LIBRELANE_IO_PROFILE) --sram-size-kib $(SRAM_SIZE_KIB) \
		$(if $(filter YES,$(HAVE_SRAM_MACRO)),--have-sram-macro) \
		--output $@

librelane-input: $(LIBRELANE_CONFIG)

librelane-doctor: $(LIBRELANE_CONFIG) $(LIBRELANE_FLOW_ROOT)/scripts/doctor.py
	@mkdir -p $(dir $(LIBRELANE_DOCTOR_RESULT))
	$(LIBRELANE_PYTHON) $(LIBRELANE_FLOW_ROOT)/scripts/doctor.py \
		--root $(ROOT_PATH) --config $(LIBRELANE_CONFIG) --lock $(LOCK_FILE) \
		--pin-map $(LIBRELANE_PIN_MAP) --pdk-root $(LIBRELANE_PDK_ROOT) \
		--output $(LIBRELANE_DOCTOR_RESULT) \
		$(if $(strip $(LIBRELANE_NETGEN_HOME)),--netgen-home $(LIBRELANE_NETGEN_HOME))

.PHONY: librelane-manifest
librelane-manifest: librelane-doctor
	$(FLOW_PYTHON) $(ROOT_PATH)/scripts/manifest.py create --root $(ROOT_PATH) \
		--lock $(LOCK_FILE) --output $(META_DIR)/librelane-chip$(if $(filter camera,$(LIBRELANE_IO_PROFILE)),-camera)-manifest.json \
		--profile $(PROFILE_NAME) \
		$(foreach var,$(CONFIG_KEY_VARS),--config $(var)=$($(var))) \
		--config SIMU=$(SIMU) --config SYNTH=$(SYNTH) --config SYNTH_RECIPE=$(SYNTH_RECIPE) \
		--config STA=$(STA) --config LIBRELANE_IO_PROFILE=$(LIBRELANE_IO_PROFILE) \
		--config LIBRELANE_NETGEN_HOME=$(if $(strip $(LIBRELANE_NETGEN_HOME)),$(abspath $(LIBRELANE_NETGEN_HOME)),)

librelane-chip: librelane-manifest
	$(FLOW_PYTHON) $(ROOT_PATH)/scripts/run_flow.py --tool librelane \
		--log $(LIBRELANE_SYNTH_LOG) --result $(LIBRELANE_SYNTH_RESULT) --cwd $(LIBRELANE_RUN_ROOT) -- \
		$(LIBRELANE_COMMAND) $(LIBRELANE_CONFIG) --manual-pdk --pdk $(LIBRELANE_PDK) \
		--pdk-root $(LIBRELANE_PDK_ROOT) --scl $(LIBRELANE_SCL) --pad $(LIBRELANE_PAD) \
		--run-tag $(LIBRELANE_RUN_TAG) --overwrite --jobs $(JOBS) $(LIBRELANE_MID_PNR_SKIP) \
		--to Yosys.Synthesis --condensed --hide-progress-bar
	$(FLOW_PYTHON) $(LIBRELANE_FLOW_ROOT)/scripts/strip_netlist_attributes.py \
		--netlist $(LIBRELANE_SYNTH_NETLIST) --report $(LIBRELANE_NOATTR_RESULT)
	$(FLOW_PYTHON) $(ROOT_PATH)/scripts/run_flow.py --tool librelane \
		--log $(LIBRELANE_LOG) --result $(LIBRELANE_RESULT) --cwd $(LIBRELANE_RUN_ROOT) -- \
		$(LIBRELANE_COMMAND) $(LIBRELANE_CONFIG) --manual-pdk --pdk $(LIBRELANE_PDK) \
		--pdk-root $(LIBRELANE_PDK_ROOT) --scl $(LIBRELANE_SCL) --pad $(LIBRELANE_PAD) \
		--run-tag $(LIBRELANE_RUN_TAG) --from Checker.YosysUnmappedCells \
		--jobs $(JOBS) $(LIBRELANE_MID_PNR_SKIP) \
		--condensed --hide-progress-bar --save-views-to $(LIBRELANE_FINAL_DIR)
	@mkdir -p $(META_DIR)
	@cp $(LIBRELANE_SYNTH_RESULT) $(LIBRELANE_META_SYNTH_RESULT)
	@cp $(LIBRELANE_RESULT) $(LIBRELANE_META_RESULT)

librelane-openroad: librelane-doctor
	cd $(LIBRELANE_RUN_ROOT) && $(LIBRELANE_COMMAND) $(LIBRELANE_CONFIG) --manual-pdk \
		--pdk $(LIBRELANE_PDK) --pdk-root $(LIBRELANE_PDK_ROOT) \
		--scl $(LIBRELANE_SCL) --pad $(LIBRELANE_PAD) \
		--run-tag $(LIBRELANE_RUN_TAG) --last-run --flow OpenInOpenROAD

librelane-klayout: librelane-doctor
	cd $(LIBRELANE_RUN_ROOT) && $(LIBRELANE_COMMAND) $(LIBRELANE_CONFIG) --manual-pdk \
		--pdk $(LIBRELANE_PDK) --pdk-root $(LIBRELANE_PDK_ROOT) \
		--scl $(LIBRELANE_SCL) --pad $(LIBRELANE_PAD) \
		--run-tag $(LIBRELANE_RUN_TAG) --last-run --flow OpenInKLayout

librelane-package: librelane-chip
	$(FLOW_PYTHON) $(LIBRELANE_FLOW_ROOT)/scripts/package.py \
		--root $(ROOT_PATH) --variant-root $(VARIANT_ROOT) \
		--run-root $(LIBRELANE_RUN_ROOT) --output $(LIBRELANE_ARCHIVE) \
		--io-profile $(LIBRELANE_IO_PROFILE)