#include "bsp/display.h"
#include "bsp/esp-bsp.h"
#include "driver/jpeg_decode.h"
#include "driver/ppa.h"
#include "esp_err.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_lv_adapter.h"
#include "lvgl.h"
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static const char *TAG = "nanami-lvgl";
static uint8_t *decoded_pixels = NULL;
static uint32_t image_width = 0;
static uint32_t image_height = 0;
static lv_image_dsc_t photo_dsc;

static uint32_t align_up_to_16(uint32_t value) { return (value + 15U) & ~15U; }

void app_main(void) {
  ESP_LOGI(TAG, "Initializing LVGL adapter");

  esp_lv_adapter_config_t adapter_cfg = ESP_LV_ADAPTER_DEFAULT_CONFIG();

  ESP_ERROR_CHECK(esp_lv_adapter_init(&adapter_cfg));

  bsp_lcd_handles_t lcd = {0};

  ESP_ERROR_CHECK(bsp_display_new_with_handles(NULL, &lcd));

  ESP_ERROR_CHECK(bsp_display_brightness_set(80));

  const esp_lv_adapter_display_config_t display_cfg = {
      .panel = lcd.panel,
      .panel_io = lcd.io,
      .profile =
          {
              .interface = ESP_LV_ADAPTER_PANEL_IF_MIPI_DSI,
              .rotation = ESP_LV_ADAPTER_ROTATE_0,
              .hor_res = BSP_LCD_H_RES,
              .ver_res = BSP_LCD_V_RES,
              .buffer_height = 50,
              .use_psram = false,
              .enable_ppa_accel = false,
              .require_double_buffer = false,
          },
      .tear_avoid_mode = ESP_LV_ADAPTER_TEAR_AVOID_MODE_TRIPLE_PARTIAL,
  };

  lv_display_t *display = esp_lv_adapter_register_display(&display_cfg);

  if (display == NULL) {
    ESP_LOGE(TAG, "Display registration failed");
    return;
  }

  ESP_ERROR_CHECK(esp_lv_adapter_start());

  ESP_ERROR_CHECK(esp_lv_adapter_lock(-1));

  lv_obj_t *screen = lv_display_get_screen_active(display);

  lv_obj_set_style_bg_color(screen, lv_color_hex(0xE8EFDF), 0);

  lv_obj_t *label = lv_label_create(screen);

  lv_label_set_text(label, "nanami-album");

  lv_obj_set_style_text_color(label, lv_color_hex(0x365442), 0);

  lv_obj_center(label);

  esp_lv_adapter_unlock();

  ESP_LOGI(TAG, "LVGL display test completed");

  ESP_LOGI(TAG, "Mounting SD card");

  ESP_ERROR_CHECK(bsp_sdcard_mount());

  FILE *file = fopen(BSP_SD_MOUNT_POINT "/photo.jpg", "rb");

  if (file == NULL) {
    ESP_LOGE(TAG, "Failed to open photo.jpg");
    return;
  }

  if (fseek(file, 0, SEEK_END) != 0) {
    fclose(file);
    return;
  }

  long file_size = ftell(file);

  if (file_size <= 0) {
    ESP_LOGE(TAG, "Invalid file size");
    fclose(file);
    return;
  }

  rewind(file);

  ESP_LOGI(TAG, "Photo size: %ld bytes", file_size);

  jpeg_decode_memory_alloc_cfg_t input_cfg = {
      .buffer_direction = JPEG_DEC_ALLOC_INPUT_BUFFER,
  };

  size_t input_capacity = 0;

  uint8_t *input_buf =
      jpeg_alloc_decoder_mem(file_size, &input_cfg, &input_capacity);

  if (input_buf == NULL) {
    ESP_LOGE(TAG, "Input allocation failed");
    fclose(file);
    return;
  }

  size_t bytes_read = fread(input_buf, 1, file_size, file);

  fclose(file);

  if (bytes_read != (size_t)file_size) {
    ESP_LOGE(TAG, "Incomplete JPEG read");
    free(input_buf);
    return;
  }
  jpeg_decode_picture_info_t info;

  ESP_ERROR_CHECK(jpeg_decoder_get_info(input_buf, bytes_read, &info));

  image_width = info.width;
  image_height = info.height;

  ESP_LOGI(TAG, "JPEG width: %" PRIu32, image_width);
  ESP_LOGI(TAG, "JPEG height: %" PRIu32, image_height);
  uint32_t padded_width = align_up_to_16(image_width);
  uint32_t padded_height = align_up_to_16(image_height);

  uint64_t output_bytes = (uint64_t)padded_width * padded_height * 3;

  if (output_bytes == 0 || output_bytes > UINT32_MAX) {
    ESP_LOGE(TAG, "Invalid image dimensions");
    free(input_buf);
    return;
  }

  jpeg_decode_memory_alloc_cfg_t output_cfg = {
      .buffer_direction = JPEG_DEC_ALLOC_OUTPUT_BUFFER,
  };

  size_t output_capacity = 0;

  decoded_pixels =
      jpeg_alloc_decoder_mem(output_bytes, &output_cfg, &output_capacity);

  if (decoded_pixels == NULL) {
    ESP_LOGE(TAG, "Output allocation failed");
    free(input_buf);
    return;
  }
  jpeg_decoder_handle_t decoder = NULL;

  jpeg_decode_engine_cfg_t engine_cfg = {
      .timeout_ms = 80,
  };

  ESP_ERROR_CHECK(jpeg_new_decoder_engine(&engine_cfg, &decoder));

  jpeg_decode_cfg_t decode_cfg = {
      .output_format = JPEG_DECODE_OUT_FORMAT_RGB888,
      .rgb_order = JPEG_DEC_RGB_ELEMENT_ORDER_BGR,
  };

  uint32_t decoded_size = 0;

  ESP_ERROR_CHECK(jpeg_decoder_process(decoder, &decode_cfg, input_buf,
                                       bytes_read, decoded_pixels,
                                       output_capacity, &decoded_size));

  ESP_LOGI(TAG, "Decoded RGB888 size: %" PRIu32 " bytes", decoded_size);

  ESP_ERROR_CHECK(jpeg_del_decoder_engine(decoder));

  free(input_buf);

  ESP_LOGI(TAG, "JPEG decode completed");
  const uint32_t scaled_width = 800;
  const uint32_t scaled_height = 600;
  const uint32_t scaled_size = scaled_width * scaled_height * 3;

  uint8_t *scaled_pixels = heap_caps_aligned_calloc(
      64, 1, scaled_size, MALLOC_CAP_DMA | MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);

  if (scaled_pixels == NULL) {
    ESP_LOGE(TAG, "PPA buffer allocation failed");
    free(decoded_pixels);
    decoded_pixels = NULL;
    return;
  }
  ppa_client_handle_t ppa_handle = NULL;

  ppa_client_config_t ppa_config = {
      .oper_type = PPA_OPERATION_SRM,
      .max_pending_trans_num = 1,
  };

  ESP_ERROR_CHECK(ppa_register_client(&ppa_config, &ppa_handle));
  ppa_srm_oper_config_t srm_config = {
      .in =
          {
              .buffer = decoded_pixels,
              .pic_w = padded_width,
              .pic_h = padded_height,
              .block_w = image_width,
              .block_h = image_height,
              .block_offset_x = 0,
              .block_offset_y = 0,
              .srm_cm = PPA_SRM_COLOR_MODE_RGB888,
          },

      .out =
          {
              .buffer = scaled_pixels,
              .buffer_size = scaled_size,
              .pic_w = scaled_width,
              .pic_h = scaled_height,
              .block_offset_x = 0,
              .block_offset_y = 0,
              .srm_cm = PPA_SRM_COLOR_MODE_RGB888,
          },

      .rotation_angle = PPA_SRM_ROTATION_ANGLE_0,
      .scale_x = 2.5f,
      .scale_y = 2.5f,
      .mode = PPA_TRANS_MODE_BLOCKING,
  };
  ESP_LOGI(TAG, "PPA scaling started");

  ESP_ERROR_CHECK(ppa_do_scale_rotate_mirror(ppa_handle, &srm_config));

  ESP_ERROR_CHECK(ppa_unregister_client(ppa_handle));

  free(decoded_pixels);
  decoded_pixels = NULL;

  ESP_LOGI(TAG, "PPA scaling completed: 800x600");
  photo_dsc.header.magic = LV_IMAGE_HEADER_MAGIC;
  photo_dsc.header.cf = LV_COLOR_FORMAT_RGB888;
  photo_dsc.header.w = scaled_width;
  photo_dsc.header.h = scaled_height;
  photo_dsc.header.stride = scaled_width * 3;

  photo_dsc.data_size = scaled_size;
  photo_dsc.data = scaled_pixels;

  ESP_ERROR_CHECK(esp_lv_adapter_lock(-1));

  lv_obj_add_flag(label, LV_OBJ_FLAG_HIDDEN);

  lv_obj_t *photo = lv_image_create(screen);

  lv_image_set_src(photo, &photo_dsc);
  lv_obj_center(photo);

  esp_lv_adapter_unlock();

  ESP_LOGI(TAG, "Photo display completed");
}
