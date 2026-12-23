# Rev 004 charger integration study

This placement study explores integrating the USB-C receptacle, single-cell charger, overvoltage/overcurrent protection controller and dual MOSFET on the DAC board. The cell connects by cable. The architecture is charge-only with playback disabled during charging.

Check that the receptacle fits the lands and has independent CC connections. Confirm the charger package and pinout, the protection IC and MOSFET orientation, and the routing from the protected output to D6/SYS. Validate charge-current programming, temperature limits and fault trips with a battery simulator before fitting a cell.

The design files in this directory document a placement study. See the [revision index](../README.md) for the subsequent routed designs.
