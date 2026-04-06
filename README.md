# Qubetics K6 Load Testing Dashboard

This subdirectory contains a powerful, custom-built Graphical User Interface (GUI) and a K6 Load Testing script. It was designed to run load tests against the 13 defined API endpoints for the Qubetics automation environment, completely independent of the existing Java test code.

## Architecture
- **`script.js`**: The pure K6 load testing script. It covers all API endpoints and can read inputs defined by environment variables. Dynamically exports test reports using K6 reporters.
- **`app.py`**: A Python Flask Backend Web Server. This fully controls the local `k6` execution, captures real-time data streaming, injects variables, and proxies K6\'s native dashboard seamlessly.
- **`templates/index.html`**: A gorgeous, reactive modern Glassmorphism frontend UI. It visually organizes the entire load execution via embedded native graphical metrics, live terminal logging, and smart interaction logic.
- **`run_gui.sh`**: A bash script to gracefully prepare your Python virtual environment and spin up the internal K6 server.

## Prerequisites

If K6 is not installed natively using your package manager, ensure that there is a `k6` binary sitting in this directory! 
*(Consult the [official k6 documentation](https://k6.io/docs/get-started/installation/) if you need to install it manually).*
The Flask dependencies simply require Python3.

## How to Run

1. Make sure the startup script is executable:
   ```bash
   chmod +x run_gui.sh
   ```
2. Run the bash script. This will prepare the Python dependencies and launch the server natively:
   ```bash
   ./run_gui.sh
   ```
3. Open your web browser and navigate directly to:
   **[http://localhost:5000](http://localhost:5000)**

## Using the Custom Dashboard

- **Target Environment URL**: Points directly to the base path of the APIs. (Default: `https://evm-backend.qubetics.work`)
- **Virtual Users (VUs)**: Concurrency level. How many synthetic "users" will barrage the APIs simultaneously.
- **Test Duration**: Specifies precisely how long the load test runs. Syntaxes supported include `30s`, `1m`, `5m`, etc.
- **Run Test**: Triggers the load runner on the server. Watch the beautiful embedded **Graphical Data** seamlessly render the K6 metrics Engine live! Let it animate.
- **Stop**: Safely halts the on-going K6 test before the normal duration completes. The dashboard systematically drops live WebSocket connections, processing a safe teardown out of the box.
- **Download HTML Report**: The moment a test completely finalizes (after a ~4 second graceful HTML compilation teardown period), this brilliantly glows bright green. Clicking it natively exports a stunning `Qubetics_LoadTest_Report.html` deep-dive analysis directly to your machine locally!
