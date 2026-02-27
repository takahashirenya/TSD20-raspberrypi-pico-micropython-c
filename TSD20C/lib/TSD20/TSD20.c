#include "TSD20.h"
#include "pico/stdlib.h"
#include "hardware/i2c.h"
#include <stdio.h>

static inline bool i2c_ok(int rc) { return rc >= 0; }

bool TSD20_write_reg(i2c_inst_t *i2c, uint8_t addr, uint8_t reg, uint8_t val)
{
    uint8_t buf[2];
    buf[0] = reg;
    buf[1] = val;

    int ret = i2c_write_blocking(i2c, addr, buf, 2, false);
    return (ret == 2);
}

bool TSD20_read_regs(i2c_inst_t *i2c,
               uint8_t addr,
               uint8_t start_reg,
               uint8_t *buf,
               size_t n)
{
    int ret = i2c_write_blocking(i2c,
                                 addr,
                                 &start_reg,
                                 1,
                                 true); 
    if (ret != 1) return false;

    ret = i2c_read_blocking(i2c,
                            addr,
                            buf,
                            n,
                            false);

    return (ret == n);
}

bool TSD20_init(TSD20_t *tsd20, i2c_inst_t *i2c, uint8_t addr)

{
    tsd20->i2c = i2c;
    tsd20->addr = addr;
    TSD20_write_reg(i2c, addr, 0x02, 0x01);
    return true;
}

bool TSD20_main(TSD20_t *tsd20, uint16_t *distance_mm)
{
    uint8_t buf[2];

    if (!TSD20_read_regs(tsd20->i2c, tsd20->addr, 0x00, buf, 2))
        return false;

    *distance_mm = (buf[0] << 8) | buf[1];
    return true;
}