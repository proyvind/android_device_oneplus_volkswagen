#
# Copyright (C) 2021-2026 The LineageOS Project
#
# SPDX-License-Identifier: Apache-2.0
#

# Keep the original bring-up setting scoped to its product.
ifeq ($(TARGET_PRODUCT),lineage_volkswagen)
WITH_ADB_INSECURE := true
endif

include device/oneplus/volkswagen/volkswagen-product.mk

PRODUCT_NAME := lineage_volkswagen
PRODUCT_MODEL := CPH2793

PRODUCT_BUILD_PROP_OVERRIDES += \
    BuildDesc="qssi_64-user 16 BP2A.250605.015 1786096716265 release-keys" \
    BuildFingerprint=OnePlus/CPH2793IN/OP6135L1:16/BP2A.250605.015/B.R4T2.4039bd9-1b18b4c-1b59a97:user/release-keys \
    DeviceName=OP6135L1 \
    DeviceProduct=CPH2793IN \
    SystemDevice=OP6135L1 \
    SystemName=CPH2793IN
