# ch6-dma-priority-load: see SPECIFICATION.md.

TEST_CPP := test_ch6_dma_priority_load.cpp
PROGS    := prog_load prog_load_fixture_mut prog_load_literal prog_load_nop prog_load_htotal

include ../harness/nanomig.mk

# Implementation record: the same package against a private copy of the NanoMig
# chip-set RTL in which the blitter is served before the Copper, made by applying
# bltabovecop.patch to a copy of the pinned submodule's minimig-aga directory
# (agnus.v: the blitter's branch of the bus allocation moves above the Copper's,
# ena_cop is held off while the blitter requests, ena_blt ignores the Copper). The
# submodule is never modified; the copy is made under obj_dir_bltabovecop/, each core
# builds in its own object directory (obj_dir_bltabovecop_<core>/) and writes its own
# output file (out_bltabovecop_<core>.txt), so obj_dir_<core>/ and out_<core>.txt stay
# those of the unmodified build, which `make test` uses.
#   make bltabovecop-test-fx68k     builds and runs the fx68k build on the copy
#   make bltabovecop-test-tg68k     builds and runs the TG68K build on the copy
# The directory of the copy is shared by its two cores and is removed and made again
# by bltabovecop-rtl: build the two cores one after the other (bltabovecop-test does).

BAC_DIR   := $(PKG_DIR)/obj_dir_bltabovecop/minimig-aga
BAC_FILES := $(patsubst $(MINIMIG_DIR)/%,$(BAC_DIR)/%,$(MINIMIG_FILES))

.PHONY: bltabovecop-rtl bltabovecop-test bltabovecop-test-fx68k bltabovecop-test-tg68k
bltabovecop-rtl:
	rm -rf obj_dir_bltabovecop
	mkdir -p obj_dir_bltabovecop
	cp -r $(MINIMIG_DIR) obj_dir_bltabovecop/minimig-aga
	cd obj_dir_bltabovecop/minimig-aga && patch -p1 < $(PKG_DIR)/bltabovecop.patch

bltabovecop-test-fx68k: bltabovecop-rtl $(BINS)
	rm -rf obj_dir_bltabovecop_fx68k out_bltabovecop_fx68k.txt
	verilator $(COMMON_VFLAGS) -Wno-BLKANDNBLK --no-assert \
		--Mdir obj_dir_bltabovecop_fx68k -cc --exe --build -j 0 \
		$(BAC_FILES) $(FX68K_FILES) $(TEST_CPP) \
		-CFLAGS "$(COMMON_CFLAGS) -DNANOMIG_CORE_NAME=fx68k"
	cp $(FX68K_DIR)/microrom.mem $(FX68K_DIR)/nanorom.mem obj_dir_bltabovecop_fx68k/
	( cd obj_dir_bltabovecop_fx68k && ./Vnanomig $(PKG_DIR) ) > out_bltabovecop_fx68k.txt; rc=$$?; cat out_bltabovecop_fx68k.txt; exit $$rc

bltabovecop-test-tg68k: bltabovecop-rtl $(BINS)
	rm -rf obj_dir_bltabovecop_tg68k out_bltabovecop_tg68k.txt
	verilator $(COMMON_VFLAGS) \
		-DENABLE_TG68K -DENABLE_AGA -DCPU_SLOW14 -DENABLE_CACHE -DCHIPRAM_CACHE -DNO_WS2812 -DDENISE_EBR \
		-I$(NANOMIG)/sim \
		--Mdir obj_dir_bltabovecop_tg68k -cc --exe --build -j 0 \
		$(call tg68k_files,$(BAC_FILES)) $(TG68K_FILE) $(TEST_CPP) \
		-CFLAGS "$(COMMON_CFLAGS) -DNANOMIG_CORE_NAME=tg68k"
	( cd obj_dir_bltabovecop_tg68k && ./Vnanomig $(PKG_DIR) ) > out_bltabovecop_tg68k.txt; rc=$$?; cat out_bltabovecop_tg68k.txt; exit $$rc

bltabovecop-test: bltabovecop-test-fx68k bltabovecop-test-tg68k
