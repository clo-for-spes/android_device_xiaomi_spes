#
# SPDX-FileCopyrightText: Paranoid Android
# SPDX-License-Identifier: Apache-2.0
#

# Inherit from framework configuration
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/aosp_base_telephony.mk)

# Inherit from spes device configuration
$(call inherit-product, device/xiaomi/spes/device.mk)

# Vanilla product, with device-declared background blur support.
TARGET_DISABLES_GMS ?= true
TARGET_INCLUDE_MICROG := false
TARGET_USES_BLUR := true
$(call inherit-product, vendor/aospa/target/product/aospa-target.mk)

# Device identifier
PRODUCT_NAME := penguin_spes
PRODUCT_DEVICE := spes
PRODUCT_BRAND := Redmi
PRODUCT_MODEL := Redmi Note 11
PRODUCT_MANUFACTURER := Xiaomi
PRODUCT_GMS_CLIENTID_BASE := android-xiaomi

# Bootanimation
TARGET_BOOT_ANIMATION_RES := 1080

# Match the real 4.19 kernel with the legacy networking feature path.
PRODUCT_SYSTEM_PROPERTIES += ro.bpf.legacy_kernel=true

# Matches the device kernel copy-output ring-buffer backport.
PRODUCT_SYSTEM_PROPERTIES += ro.bpf.ringbuf_output=true

# Keep warnings/errors, without hot-path verbose logs in release builds.
ifeq ($(TARGET_BUILD_VARIANT),user)
PRODUCT_SYSTEM_PROPERTIES += \
    log.tag.RecentTasksController=W \
    log.tag.WindowManagerShell=W \
    log.tag.WindowManager=W \
    log.tag.AdbDebuggingManager=I \
    log.tag.LOWI-9.0.1.89.z=W
endif
