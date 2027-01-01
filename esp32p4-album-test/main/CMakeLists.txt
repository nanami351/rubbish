idf_component_register(
    SRCS "hello_world_main.c"
    PRIV_REQUIRES esp_lcd esp_lvgl_adapter lvgl esp_driver_jpeg esp_driver_ppa
    INCLUDE_DIRS "."
)
