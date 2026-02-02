import sdr_manager
from web_server import app

if __name__ == '__main__':
    # Start the SDR listener (or mock) in a background thread
    sdr_manager.start_background_thread()
    
    # Run the Flask web server
    app.run(host='0.0.0.0', port=5000)
