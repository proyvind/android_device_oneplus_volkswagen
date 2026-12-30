#
# Copyright (C) 2021-2026 The LineageOS Project
#
# SPDX-License-Identifier: Apache-2.0
#

include device/oneplus/volkswagen/volkswagen-product.mk

PRODUCT_NAME := lineage_volkswagen_cph2795
PRODUCT_MODEL := CPH2795

# ODM selects the EU or ROW identity from the hardware revision.
# Keep the Lineage-generated fingerprint for this build.
PRODUCT_BUILD_PROP_OVERRIDES += \
    DeviceName=OP6135L1 \
    DeviceProduct=CPH2795 \
    SystemDevice=OP6135L1 \
    SystemName=CPH2795
