
from machine import ADC, Pin
import time

# GP26 = ADC0 (use standard ADC input, not temperature sensor)
adc = ADC(26)

# Divider resistors (ohms) - For higher voltage solar cells  
R1 = 300_000   # 300k
R2 = 100_000   # 100k  
DIV_MULT = (R1 + R2) / R2  # = 4.0 (can measure up to ~13.2V safely)
# NOTE: Add 0.1µF capacitor across R2 for noise filtering

VREF = 3.3
ADC_MAX = 4095

# Battery voltage to percentage mapping (for 3.7V Li-ion)
BATT_MIN_V = 3.0   # 0% - cutoff voltage
BATT_MAX_V = 4.2   # 100% - fully charged

def voltage_to_percentage(voltage):
    """Convert battery voltage to percentage using Li-ion discharge curve"""
    if voltage <= BATT_MIN_V:
        return 0.0
    elif voltage >= BATT_MAX_V:
        return 100.0
    
    # Li-ion discharge curve approximation
    # More accurate curve with multiple segments
    if voltage < 3.3:
        # 3.0V to 3.3V = 0% to 10% (steep drop)
        return (voltage - BATT_MIN_V) / (3.3 - BATT_MIN_V) * 10.0
    elif voltage < 3.6:
        # 3.3V to 3.6V = 10% to 50% 
        return 10.0 + (voltage - 3.3) / (3.6 - 3.3) * 40.0
    elif voltage < 3.9:
        # 3.6V to 3.9V = 50% to 90%
        return 50.0 + (voltage - 3.6) / (3.9 - 3.6) * 40.0
    else:
        # 3.9V to 4.2V = 90% to 100%
        return 90.0 + (voltage - 3.9) / (BATT_MAX_V - 3.9) * 10.0

def read_battery_voltage(samples=50):  # More samples for stability
    # Discard first few readings to let ADC settle
    for _ in range(5):
        adc.read_u16()
        time.sleep_ms(1)
    
    total = 0
    readings = []
    for _ in range(samples):
        reading = adc.read_u16()
        readings.append(reading)
        total += reading
        time.sleep_ms(10)  # Slower sampling for stability
    
    # Remove outliers (basic filter)
    readings.sort()
    # Use middle 80% of readings
    start_idx = len(readings) // 10
    end_idx = len(readings) - start_idx
    filtered_readings = readings[start_idx:end_idx]
    avg_u16 = sum(filtered_readings) / len(filtered_readings)

    # Convert u16 to 12-bit equivalent scale
    reading_12 = avg_u16 * (ADC_MAX / 65535)

    v_adc = (reading_12 / ADC_MAX) * VREF
    v_bat = v_adc * DIV_MULT
    
    # Debug info
    battery_percent = voltage_to_percentage(v_bat)
    print(f"  Raw ADC u16: {avg_u16:.1f} (min: {min(readings)}, max: {max(readings)})")
    print(f"  ADC voltage: {v_adc:.3f}V")
    print(f"  Calculated voltage: {v_bat:.3f}V")
    print(f"  Battery percentage: {battery_percent:.1f}%")
    print(f"  Reading stability: ±{(max(readings)-min(readings))/2:.1f} counts")
    
    # Check for saturation
    if avg_u16 > 60000:  # Near max of 65535
        print("  ⚠️  WARNING: ADC near saturation - voltage may be higher!")
    
    # Check for unstable readings
    if max(readings) - min(readings) > 5000:
        print("  ⚠️  WARNING: Unstable readings - check connections!")
    
    return v_bat, battery_percent

while True:
    print("\n--- Battery Reading ---")
    # TEMP TEST: Disconnect solar cell and connect GPIO26 directly to 3.3V via 10k resistor
    # This should give very stable readings around 32768 if hardware is good
    voltage, percentage = read_battery_voltage()
    print(f"Final Battery: {voltage:.3f}V ({percentage:.1f}%)")
    time.sleep(2)

