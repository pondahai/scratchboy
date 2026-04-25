# 3B+ DSPI_BUS_CLOCK_DIVISOR=6
# 3B DSPI_BUS_CLOCK_DIVISOR=13
  cmake -DARMV8A=ON -DWAVESHARE35B_ILI9486=ON -DUSE_DMA_TRANSFERS=ON -DSTATISTICS=0 -DSPI_BUS_CLOCK_DIVISOR=6 ..

LCD為ILI9488
cmake -DILI9486L=ON -DGPIO_TFT_DATA_CONTROL=24 -DGPIO_TFT_RESET_PIN=25 -DARMV8A=ON -DUSE_DMA_TRANSFERS=ON -DSTATISTICS=0 -DSPI_BUS_CLOCK_DIVISOR=8 -DGPIO_TFT_BACKLIGHT=13 .. 
../config.h 
打開 #define BACKLIGHT_CONTROL
打開 #define NO_THROTTLING
打開 #define USE_GPU_VSYNC

必須在fbcp源碼fbcp-ili9341.cpp 中將
          uint16_t r = (pixel >> 8) & 0xFC;
          uint16_t g = (pixel >> 3) & 0xF8;
          uint16_t b = (pixel << 3) & 0xFC;
 改為
          uint16_t r = (pixel >> 10) & 0x03f;
          uint16_t g = (pixel >> 5) & 0x03f;
          uint16_t b = (pixel << 1) & 0x03f;


  make -j

