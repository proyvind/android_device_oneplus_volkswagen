#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Exercise product discovery without an Android checkout or vendor files.
set -eu
root=$(CDPATH='' cd -- "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/device/oneplus"
ln -s "$root" "$tmp/device/oneplus/volkswagen"
cd "$tmp"
for target in lineage_volkswagen lineage_volkswagen_cph2795; do
    make -rR -f - TARGET_PRODUCT="$target" <<'MAKE'
LOCAL_DIR := device/oneplus/volkswagen
include $(LOCAL_DIR)/AndroidProducts.mk

# Android clears product variables between imports. Global flags survive.
define load-product
PRODUCT_NAME :=
PRODUCT_MODEL :=
PRODUCT_DEVICE :=
PRODUCT_BUILD_PROP_OVERRIDES :=
include $(1)
$$(if $$(filter $$(TARGET_PRODUCT),$$(PRODUCT_NAME)),\
    $$(eval model := $$(PRODUCT_MODEL))\
    $$(eval device := $$(PRODUCT_DEVICE))\
    $$(eval props := $$(PRODUCT_BUILD_PROP_OVERRIDES)))
endef
$(foreach product,$(PRODUCT_MAKEFILES),$(eval $(call load-product,$(product))))

ifeq ($(TARGET_PRODUCT),lineage_volkswagen_cph2795)
expected := CPH2795
sku := CPH2795
ifneq ($(strip $(WITH_ADB_INSECURE)),)
$(error unexpected global WITH_ADB_INSECURE on CPH2795)
endif
ifneq ($(filter BuildDesc=% BuildFingerprint=%,$(props)),)
$(error CPH2795 must use generated build identity)
endif
else
expected := CPH2793
sku := CPH2793IN
ifeq ($(filter BuildFingerprint=OnePlus/CPH2793IN/%,$(props)),)
$(error original fingerprint missing)
endif
endif
ifneq ($(device)/$(model),volkswagen/$(expected))
$(error missing or wrong product $(device)/$(model))
endif
identity := DeviceName=OP6135L1 DeviceProduct=$(sku) SystemDevice=OP6135L1 SystemName=$(sku)
ifneq ($(sort $(filter DeviceName=% DeviceProduct=% SystemDevice=% SystemName=%,$(props))),$(sort $(identity)))
$(error incorrect identity for $(TARGET_PRODUCT))
endif
all:
	@echo "PASS $(TARGET_PRODUCT) $(model) $(sku)"
MAKE
done
