#include <stdio.h>
#include "pico/stdlib.h"
#include "hardware/i2c.h"
#include "pico/cyw43_arch.h"
#include "TSD20.h"

#define I2C_PORT i2c0
#define I2C_SDA 0
#define I2C_SCL 1




int main()
{
    stdio_init_all();

    // Initialise the Wi-Fi chip
    if (cyw43_arch_init()) {
        printf("Wi-Fi init failed\n");
        return -1;
    }

    // I2C Initialisation. Using it at 400Khz.
    i2c_init(I2C_PORT, 400*1000);
    
    gpio_set_function(I2C_SDA, GPIO_FUNC_I2C);
    gpio_set_function(I2C_SCL, GPIO_FUNC_I2C);
    gpio_pull_up(I2C_SDA);
    gpio_pull_up(I2C_SCL);
    // For more examples of I2C use see https://github.com/raspberrypi/pico-examples/tree/master/i2c

    TSD20_t tsd;
    TSD20_init(&tsd, i2c0, 0x52);

    uint16_t distance;

    while (true)
    {
        if (TSD20_main(&tsd, &distance))
        {
            printf("%u mm\n", distance);
        }
        else
        {
            printf("I2C read error\n");
        }
        sleep_ms(50);
    }
}
