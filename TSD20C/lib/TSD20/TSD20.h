#pragma once

#include <stdint.h>
#include <stdbool.h>

typedef struct i2c_inst i2c_inst_t;

#define TSD20_I2C_ADDR 0x52

#ifdef __cplusplus
extern "C" {
#endif

    typedef struct
    {
        i2c_inst_t *i2c;  /* example: i2c0 / i2c1 */
        uint8_t addr;     /* I2C address */
    } TSD20_t;

    bool TSD20_init(TSD20_t *tsd20, i2c_inst_t *i2c, uint8_t addr);
    bool TSD20_main(TSD20_t *tsd20, uint16_t *distance_mm);

#ifdef __cplusplus
}
#endif