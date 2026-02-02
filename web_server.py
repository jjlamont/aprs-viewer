from flask import Flask, render_template, jsonify, request
import sdr_manager

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/packets')
def get_packets():
    return jsonify(list(sdr_manager.packets))

@app.route('/api/clear', methods=['POST'])
def clear_packets():
    sdr_manager.packets.clear()
    return jsonify({'status': 'success'})

@app.route('/api/status')
def get_status():
    return jsonify(sdr_manager.sdr_status)

@app.route('/api/restart', methods=['POST'])
def restart_sdr():
    if not sdr_manager.sdr_status['operational']:
        sdr_manager.start_background_thread()
        return jsonify({'status': 'success'})
    return jsonify({'status': 'error', 'message': 'SDR is already operational'}), 400
