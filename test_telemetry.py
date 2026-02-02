import sys
import os

# Mock dprint for testing
def dprint(msg):
    print(msg)

# Import the functions and global dict
from aprs_parser import parse_aprs, telemetry_defs

def test_telemetry():
    print("\nTesting Telemetry Decoding...")

    # 1. Setup Definitions
    # eqns: a=0, b=1.2, c=10 for Ch1. Others default to 0, 1, 0.
    eqns_raw = "W9AUV>APRS,WIDE1-1,WIDE2-1::W9AUV   :EQNS.0,1.2,10,0,1,0,0,1,0,0,1,0,0,1,0"
    parm_raw = "W9AUV>APRS,WIDE1-1,WIDE2-1::W9AUV   :PARM.Temp,Hum,Volt,Ch4,Ch5"
    unit_raw = "W9AUV>APRS,WIDE1-1,WIDE2-1::W9AUV   :UNIT.degC,%,V,ch4,ch5"
    
    print("\nParsing Definitions...")
    import aprslib
    print(f"EQNS Raw Parse: {aprslib.parse(eqns_raw)}")
    
    p1 = parse_aprs(f"APRS: {eqns_raw}")
    print(f"Defs after EQNS: {telemetry_defs.get('W9AUV')}")
    p2 = parse_aprs(f"APRS: {parm_raw}")
    print(f"Defs after PARM: {telemetry_defs.get('W9AUV')}")
    p3 = parse_aprs(f"APRS: {unit_raw}")
    print(f"Defs after UNIT: {telemetry_defs.get('W9AUV')}")
    
    # 2. Parse a data packet
    data_raw = "W9AUV>APMI06,W9AZ-2*,W9AZ-1*,WIDE2*:T#122,100,182,012,044,066,00000000"
    
    print("\nParsing Telemetry Data Packet...")
    result = parse_aprs(f"APRS: {data_raw}")
    
    print("\nDecoded Telemetry Readings:")
    readings = result.get('telemetry', [])
    for r in readings:
        print(f"  {r['name']}: {r['value']} {r['unit']} (raw: {r['raw']})")
    
    # 3. Verify specifically the first channel math
    # Raw: 100, EQNS: 0, 1.2, 10
    # Expected: 0*(100^2) + 1.2*100 + 10 = 120 + 10 = 130
    if not readings:
        print("ERROR: No telemetry readings found!")
        sys.exit(1)
        
    temp = readings[0]
    print(f"\nVerification: Channel 1 Value = {temp['value']}, Expected = 130.0")
    if temp['value'] == 130.0:
        print("Telemetry Math PASSED!")
    else:
        print(f"Telemetry Math FAILED! Got {temp['value']}, expected 130.0")
        sys.exit(1)

    # 4. Verify position fields
    # data_raw = "W9AUV>APMI06,W9AZ-2*,W9AZ-1*,WIDE2*:T#122,100,182,012,044,066,00000000"
    pos_raw = "ND9G-7>APN000,W9AZ-2*,WIDE1*,W9AZ-1*,WIDE2*:=4116.84N/08724.07W-209/000/A=000705"
    print("\nParsing Position Packet for Alt/Speed/Course...")
    pos_result = parse_aprs(f"APRS: {pos_raw}")
    
    # Use round() for float comparison
    alt = pos_result.get('altitude')
    speed = pos_result.get('speed')
    course = pos_result.get('course')
    alt_unit = pos_result.get('altitude_unit', 'm')
    
    print(f"  Alt: {alt} {alt_unit}")
    print(f"  Speed: {speed} {pos_result.get('speed_unit', 'kn')}")
    print(f"  Course: {course}°")
    
    if alt_unit == 'ft':
        assert round(alt, 1) == 705.0
    else:
        assert round(alt, 3) == 214.884 
        
    assert course == 209
    assert speed == 0.0 or speed == '' or speed is None
    print("Position Fields PASSED!")
    
    print("\nALL TESTS PASSED!")

if __name__ == "__main__":
    test_telemetry()
