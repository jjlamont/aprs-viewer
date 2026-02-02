import subprocess
import threading
import time
import collections
import datetime
import random
import select
from config import FREQUENCY, SAMPLE_RATE, MAX_PACKETS, MOCK_MODE, dprint
from aprs_parser import parse_aprs

# Shared storage
packets = collections.deque(maxlen=MAX_PACKETS)
sdr_thread = None
running_processes = []
sdr_status = {
    'operational': False,
    'message': 'Starting...',
    'last_packet_time': None,
    'mode': 'MOCK' if MOCK_MODE else 'HARDWARE'
}

def stop_sdr():
    global running_processes
    for p in running_processes:
        try:
            if p.poll() is None:
                p.terminate()
                time.sleep(0.1)
                if p.poll() is None: p.kill()
        except: pass
    running_processes = []

def rtl_fm_listener():
    global sdr_status, running_processes
    
    stop_sdr()
    
    # Only set Initializing if we aren't already in a persistent error state
    if sdr_status.get('operational', False) or 'Error' not in sdr_status.get('message', ''):
        sdr_status['operational'] = False
        sdr_status['message'] = 'Initializing SDR...'
    
    dprint(f"Starting SDR listener for {FREQUENCY}...")
    rtl_cmd = ["rtl_fm", "-f", FREQUENCY, "-s", SAMPLE_RATE, "-"]
    mm_cmd = ["multimon-ng", "-a", "AFSK1200", "-A", "-t", "raw", "-"]
    
    try:
        p_rtl = subprocess.Popen(rtl_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1, errors='replace')
        p_mm = subprocess.Popen(mm_cmd, stdin=p_rtl.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1, errors='replace')
        p_rtl.stdout.close()
        running_processes = [p_rtl, p_mm]
        
        restart_needed = [False]
        critical_error = [None]
        
        def monitor_stderr(process, name):
            try:
                dprint(f"Monitoring stderr for {name}")
                for line in process.stderr:
                    line = line.strip()
                    if not line: continue
                    dprint(f"DEBUG [{name} stderr]: {line}")
                    
                    lower_line = line.lower()
                    if any(err in lower_line for err in ['usb_claim_interface error', 'failed to open', 'usb_open', 'no devices found', 'transfer status', 'error']):
                        sdr_status['operational'] = False
                        sdr_status['message'] = f'SDR Error: {line[:60]}'
                        critical_error[0] = line
                        restart_needed[0] = True
                        dprint(f"CRITICAL ERROR detected for {name}: {line}")
            except Exception as e:
                dprint(f"Error monitoring {name} stderr: {e}")

        threading.Thread(target=monitor_stderr, args=(p_rtl, "rtl_fm"), daemon=True).start()
        threading.Thread(target=monitor_stderr, args=(p_mm, "multimon-ng"), daemon=True).start()
        
        time.sleep(2)
        if p_rtl.poll() is not None:
            raise Exception(f"rtl_fm exited early with code {p_rtl.poll()}")
        if p_mm.poll() is not None:
            raise Exception(f"multimon-ng exited early with code {p_mm.poll()}")
            
        if not restart_needed[0]:
            sdr_status['operational'] = True
            sdr_status['message'] = 'RTL-SDR operational'
            dprint("SDR processes initialized successfully.")
        
        while not restart_needed[0]:
            ready, _, _ = select.select([p_mm.stdout], [], [], 1.0)
            if ready:
                line = p_mm.stdout.readline()
                if not line: break 
                pkt = parse_aprs(line)
                if pkt:
                    packets.appendleft(pkt)
                    sdr_status['last_packet_time'] = datetime.datetime.now().isoformat()
                    dprint(f"Packet received: {pkt.get('source')} -> {pkt.get('dest')}")
            
            if p_rtl.poll() is not None or p_mm.poll() is not None:
                break
                
    except Exception as e:
        sdr_status['operational'] = False
        if not critical_error[0]:
            sdr_status['message'] = f'Connection Error: {str(e)}'
        dprint(f"SDR listener exception: {e}")
    
    dprint("SDR listener thread terminating.")
    stop_sdr()

def mock_packet_generator():
    global sdr_status
    sdr_status['operational'] = True
    sdr_status['message'] = 'Mock mode active'
    while True:
        time.sleep(random.uniform(2, 5))
        mock_calls = ["KM6LYW-9", "KI6NAZ", "W6AF", "N0CALL"]
        call = random.choice(mock_calls)
        lat = 37.0 + random.random()
        lon = -121.0 - random.random()
        # Simple lat/lon string building for mock
        lat_str = f"{int(abs(lat)):02d}{int((abs(lat)%1)*60):02d}.00N"
        lon_str = f"{int(abs(lon)):03d}{int((abs(lon)%1)*60):02d}.00W"
        
        r = random.random()
        if r > 0.8:
            seq = random.randint(0, 255)
            raw_msg = f"W9AUV>APMI06,WIDE1-1:T#{seq:03d},182,110,034,085,066,00000000"
        elif r > 0.4:
            raw_msg = f"{call}>APRS,WIDE1-1,WIDE2-1:!{lat_str}/{lon_str}-000/000/A=000000Mock"
        else:
            raw_msg = f"{call}>APRS,WIDE1-1,WIDE2-1:!{lat_str}/{lon_str}>Mock Packet"
        
        pkt = parse_aprs(f"APRS: {raw_msg}")
        if pkt:
            packets.appendleft(pkt)
            sdr_status['last_packet_time'] = datetime.datetime.now().isoformat()

def start_background_thread():
    global sdr_thread
    sdr_thread = threading.Thread(target=mock_packet_generator if MOCK_MODE else rtl_fm_listener, daemon=True)
    sdr_thread.start()
