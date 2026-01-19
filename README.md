# Raspberry Pi Pico Battery Level Monitor

A simple and accurate battery voltage monitoring system for 3.7V lithium-ion batteries using a Raspberry Pi Pico. Designed to work with solar charging systems and provides both voltage readings and battery percentage estimates.

## Features

- Accurate voltage measurement up to 13.2V (supports solar panel input)
- Battery percentage calculation based on Li-ion discharge curve
- Noise filtering and outlier rejection for stable readings
- Voltage divider with proper impedance for reliable measurements
- Built-in stability monitoring and warnings

## Components Required

### Electronics
- 1x Raspberry Pi Pico
- 1x 300kΩ resistor (R1)
- 1x 100kΩ resistor (R2) 
- 1x 0.1µF ceramic capacitor (noise filtering)
- Breadboard or PCB for connections
- Jumper wires

### Battery/Power
- 3.7V Li-ion battery
- Solar panel (optional, for charging system)

## Circuit Diagram

```
Battery/Solar+ ──[300kΩ R1]──┬──[100kΩ R2]──── Pico GND
                             │       │
                             │   [0.1µF cap]
                             │
                          GPIO26 (ADC0)

Battery/Solar- ──────────────────────────────── Pico GND
```

## Wiring Instructions

1. **Voltage Divider:**
   - Connect battery positive to one end of 300kΩ resistor (R1)
   - Connect other end of R1 to GPIO26 and one end of 100kΩ resistor (R2)
   - Connect other end of R2 to Pico GND

2. **Noise Filter:**
   - Connect 0.1µF ceramic capacitor across R2 (parallel to R2)
   - One leg to GPIO26, other leg to GND

3. **Ground Connection (CRITICAL):**
   - Connect battery/solar negative directly to Pico GND
   - This is essential for stable readings

## Voltage Ranges

- **Measurement Range:** 0V to 13.2V input
- **Battery Levels:**
  - 4.2V = 100% (fully charged)
  - 3.9V = 90%
  - 3.6V = 50%  
  - 3.3V = 10%
  - 3.0V = 0% (cutoff voltage)

## Code Features

### Voltage Measurement
- Uses GPIO26 (ADC0) for analog input
- 50-sample averaging with outlier rejection
- Converts 16-bit ADC readings to actual voltage
- 4:1 voltage division ratio compensation

### Battery Percentage
- Multi-segment Li-ion discharge curve
- Accurate percentage calculation
- Handles solar charging voltages (>4.2V = 100%)

### Stability Monitoring
- Reports min/max ADC values
- Calculates reading stability (±counts)
- Warnings for unstable readings or saturation

## Installation

1. Copy `battery-level.py` to your Raspberry Pi Pico
2. Build the circuit according to the wiring diagram
3. Run the code using Thonny or your preferred MicroPython environment

## Usage

The code continuously monitors the battery and outputs readings every 2 seconds:

```
--- Battery Reading ---
  Raw ADC u16: 25432.1 (min: 25201, max: 25667)
  ADC voltage: 1.281V
  Calculated voltage: 3.842V
  Battery percentage: 78.3%
  Reading stability: ±233.0 counts
Final Battery: 3.842V (78.3%)
```

### Output Explanation
- **Raw ADC u16:** 16-bit ADC reading (0-65535)
- **ADC voltage:** Voltage seen at GPIO26 (after voltage divider)
- **Calculated voltage:** Actual battery/input voltage
- **Battery percentage:** Li-ion battery level estimate
- **Reading stability:** Measurement consistency indicator

## Troubleshooting

### Erratic Readings
- **Check ground connection** - Battery negative MUST connect to Pico GND
- **Verify wiring** - Loose connections cause noise
- **Add capacitor** - 0.1µF across R2 filters electrical noise
- **Shorten wires** - Long wires act as antennas

### Always Reads 100%
- Check if voltage exceeds 4.2V (solar panel in bright sun)
- Verify voltage divider ratios
- Ensure ADC isn't saturated (>60,000 counts)

### Unstable Readings Warning
- Indicates >5000 count variation between readings
- Usually caused by poor connections or missing ground
- Check all solder joints and connections

## Design Notes

### Why 300kΩ/100kΩ Resistors?
- **High impedance** minimizes current draw from battery
- **4:1 ratio** allows measurement up to 13.2V safely
- **Current draw:** Only ~0.33mA at 13V input

### Why 0.1µF Capacitor?
- Filters high-frequency electrical noise
- Prevents erratic readings from switching supplies, WiFi, etc.
- Essential for stable measurements with high-impedance voltage divider

### Ground Connection Critical
Without proper ground connection between battery negative and Pico GND:
- ADC has no stable reference voltage
- Readings become random and erratic
- Circuit acts like an antenna picking up noise

## Modifications

### For Different Battery Types
Update the voltage ranges in the `voltage_to_percentage()` function:
- **LiFePO4:** 2.8V-3.6V range
- **Lead Acid:** 10.5V-12.6V range (adjust voltage divider accordingly)

### For Higher Voltages
Increase R1 value to handle higher input voltages:
- **24V max:** Use R1=680kΩ, R2=100kΩ
- **48V max:** Use R1=1.4MΩ, R2=100kΩ

## License

MIT License - feel free to use and modify for your projects.