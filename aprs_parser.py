import datetime
import aprslib
from config import USE_IMPERIAL

# Telemetry definitions keyed by callsign
telemetry_defs = {
    'W9AUV': {
        'parms': ['Temp', 'Batt', 'ExtV', 'An4', 'An5'],
        'units': ['degC', 'V', 'V', '', ''],
        'eqns': [[0, 0.588, -50], [0, 0.1, 0], [0, 0.1, 0], [0, 1, 0], [0, 1, 0]]
    }
}

def parse_aprs(line):
    """
    Parses APRS packets using aprslib and custom telemetry logic.
    """
    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = line.strip()
        
        if not line.startswith('APRS:'):
            return None

        content = line[6:]
        parsed = {}
        raw_source = 'Unknown'
        raw_dest = ''
        
        # Pre-extract basic header info (Source>Dest) manually
        try:
            if '>' in content:
                header_part = content.split(':', 1)[0]
                src_dst = header_part.split('>')[0]
                raw_source = src_dst
                if '>' in header_part:
                    after_src = header_part.split('>')[1]
                    raw_dest = after_src.split(',')[0]
        except:
            pass
            
        # 1. SPECIAL CASE: Telemetry Data (T#)
        if 'T#' in content:
            try:
                t_idx = content.find('T#')
                if t_idx != -1:
                    t_part = content[t_idx:].split(' ')[0]
                    parts = t_part[2:].split(',')
                    if len(parts) >= 6:
                        seq = parts[0]
                        vals = [int(v) for v in parts[1:6] if v.isdigit()]
                        
                        # Apply equations
                        readings = []
                        defs = telemetry_defs.get(raw_source, {})
                        parms = defs.get('parms', [f'Ch{i+1}' for i in range(5)])
                        units = defs.get('units', ['' for _ in range(5)])
                        eqns = defs.get('eqns', [[0, 1, 0] for _ in range(5)])
                        
                        for i, val in enumerate(vals[:5]):
                            a, b, c = eqns[i] if i < len(eqns) else [0, 1, 0]
                            reading_val = a * (val**2) + b * val + c
                            readings.append({
                                'name': parms[i] if i < len(parms) else f'Ch{i+1}',
                                'value': round(reading_val, 2),
                                'unit': units[i] if i < len(units) else '',
                                'raw': val
                            })
                        
                        return {
                            'timestamp': timestamp,
                            'source': raw_source,
                            'dest': raw_dest,
                            'path': content.split(':', 1)[0].split('>', 1)[1].split(',') if '>' in content and ':' in content else [],
                            'telemetry': readings,
                            'latitude': '',
                            'longitude': '',
                            'altitude': '',
                            'altitude_unit': '',
                            'speed': '',
                            'speed_unit': '',
                            'course': '',
                            'symbol': '',
                            'symbol_table': '',
                            'raw': content,
                            'comment': t_part
                        }
            except: pass

        # 2. Standard Parsing for other packets
        try:
            parsed = aprslib.parse(content)
            callsign = parsed.get('from', raw_source)
            
            # Additional Definition Handling (PARM, UNIT, EQNS)
            if any(x in content for x in ['PARM', 'UNIT', 'EQNS']):
                msg_text = parsed.get('message_text') or parsed.get('text', '')
                if ':' in msg_text and '.' in msg_text:
                    try:
                        parts = [p.strip() for p in msg_text.split(':') if p.strip()]
                        for part in parts:
                            if '.' in part and any(k in part for k in ['PARM', 'UNIT', 'EQNS']):
                                type_part, data_part = part.split('.', 1)
                                type_part = type_part.strip()
                                data_list = [d.strip() for d in data_part.split(',')]
                                
                                target = parts[0] if (len(parts) > 1 and parts[0] != type_part) else callsign
                                target = target.strip()

                                if target not in telemetry_defs:
                                    telemetry_defs[target] = {'parms': [], 'units': [], 'eqns': []}
                                    
                                if 'PARM' in type_part:
                                    telemetry_defs[target]['parms'] = data_list
                                elif 'UNIT' in type_part:
                                    telemetry_defs[target]['units'] = data_list
                                elif 'EQNS' in type_part:
                                    coeffs = [float(x) for x in data_list]
                                    telemetry_defs[target]['eqns'] = [coeffs[i:i+3] for i in range(0, len(coeffs), 3)]
                    except: pass

        except:
            parsed = {'from': raw_source, 'to': raw_dest, 'comment': f"Unparsed: {content}"}

        # Units conversion for position data
        alt_val = parsed.get('altitude', '')
        spd_val = parsed.get('speed', '')
        alt_unit = 'm'
        spd_unit = 'kn'

        if USE_IMPERIAL:
            if alt_val != '' and alt_val is not None:
                alt_val = round(alt_val * 3.28084, 1) # m to ft
                alt_unit = 'ft'
            if spd_val != '' and spd_val is not None:
                spd_val = round(spd_val * 1.15078, 1) # knots to mph
                spd_unit = 'mph'

        packet_data = {
            'timestamp': timestamp,
            'source': parsed.get('from', raw_source),
            'dest': parsed.get('to', raw_dest),
            'path': parsed.get('path', []),
            'latitude': parsed.get('latitude', ''),
            'longitude': parsed.get('longitude', ''),
            'altitude': alt_val,
            'altitude_unit': alt_unit,
            'speed': spd_val,
            'speed_unit': spd_unit,
            'course': parsed.get('course', ''),
            'symbol': parsed.get('symbol', ''),
            'symbol_table': parsed.get('symbol_table', ''),
            'comment': parsed.get('comment', ''),
            'telemetry': parsed.get('telemetry_readings', []),
            'raw': content
        }
        return packet_data

    except Exception as e:
        print(f"Error processing line: {line} - {e}")
        return None
