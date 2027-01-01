#include "esp_err.h"
#include "esp_log.h"
#include "esp_lv_adapter.h"
#include "lvgl.h"
#include "bsp/display.h"

static const char *TAG = "nanami-lvgl";

void app_main(void)
{
    ESP_LOGI(TAG, "Initializing LVGL adapter");

    esp_lv_adapter_config_t adapter_cfg =
        ESP_LV_ADAPTER_DEFAULT_CONFIG();

    ESP_ERROR_CHECK(esp_lv_adapter_init(&adapter_cfg));

    bsp_lcd_handles_t lcd = {0};

    ESP_ERROR_CHECK(
        bsp_display_new_with_handles(NULL, &lcd)
    );

    ESP_ERROR_CHECK(bsp_display_brightness_set(80));

    const esp_lv_adapter_display_config_t display_cfg = {
        .panel = lcd.panel,
        .panel_io = lcd.io,
        .profile = {
            .interface = ESP_LV_ADAPTER_PANEL_IF_MIPI_DSI,
            .rotation = ESP_LV_ADAPTER_ROTATE_0,
            .hor_res = BSP_LCD_H_RES,
            .ver_res = BSP_LCD_V_RES,
            .buffer_height = 50,
            .use_psram = false,
            .enable_ppa_accel = false,
            .require_double_buffer = false,
        },
        .tear_avoid_mode =
            ESP_LV_ADAPTER_TEAR_AVOID_MODE_TRIPLE_PARTIAL,
    };

    lv_display_t *display =
        esp_lv_adapter_register_display(&display_cfg);

    if (display == NULL) {
        ESP_LOGE(TAG, "Display registration failed");
        return;
    }

    ESP_ERROR_CHECK(esp_lv_adapter_start());

    ESP_ERROR_CHECK(esp_lv_adapter_lock(-1));

    lv_obj_t *screen = lv_display_get_screen_active(display);

    lv_obj_set_style_bg_color(
        screen, lv_color_hex(0xE8EFDF), 0
    );

    lv_obj_t *label = lv_label_create(screen);

    lv_label_set_text(label, "nanami-album");

    lv_obj_set_style_text_color(
        label, lv_color_hex(0x365442), 0
    );

    lv_obj_center(label);

    esp_lv_adapter_unlock();

    ESP_LOGI(TAG, "LVGL display test completed");
}
