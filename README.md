# Ghostline Truck Nav (ETS2 / ATS)

A phone-friendly live dashboard for Euro Truck Simulator 2 and American Truck Simulator. It displays the game's live truck position, speed, speed limit, destination distance and ETA. The position trail is drawn on a lightweight local-coordinate map, so it does not pretend the simulator's world coordinates are real-world GPS coordinates.

## Run it on your phone

1. Install and start a compatible ETS2/ATS telemetry server on your gaming PC. It must expose the JSON endpoints `/api/ets2/telemetry` and `/api/ats/telemetry` on port `25555` (the usual default for the Funbit ETS2 Telemetry Server). This project does not include or replace that game telemetry server.
2. Install Python 3 on the gaming PC if it is not already installed.
3. Download/clone this repository. Open a terminal in the project folder and run:

   ```bash
   python server.py
   ```

   On Windows, `py server.py` also works. If your telemetry server uses a different port, use `python server.py --telemetry-port 12345`.
4. Allow Python through the PC's firewall for your **private/local network** when prompted. Keep the PC and phone on the same Wi-Fi/LAN.
5. Find the gaming PC's local IPv4 address (for example `192.168.1.25`) and open `http://192.168.1.25:8080/` in your phone browser.
6. Launch ETS2 or ATS. The status should change to **Connected** when the telemetry server reports an active game. Use Settings to choose a game explicitly if automatic detection does not match your telemetry setup.

The bridge serves this app and forwards only the two known game telemetry endpoints to `127.0.0.1:25555`. This same-origin setup avoids the common phone-browser CORS and HTTPS-to-local-HTTP problems. Do not expose port 8080 to the public internet; it is intended for a trusted home LAN.

## Features

- Responsive phone layout and installable PWA shell when hosted over HTTPS.
- Offline-cached app shell; live game telemetry necessarily requires the gaming PC and telemetry server.
- Automatic ETS2/ATS detection or manual game selection.
- Live speed and limit converted from telemetry metres/second to km/h, game navigation distance/ETA, connection status, and a short truck-position trail.
- Optional telemetry bridge URL in settings for advanced setups.

## Troubleshooting

- **Waiting for game:** verify the telemetry server works on the gaming PC and that the game is running. Open `http://127.0.0.1:8080/health` on the PC to check the app bridge, and check that the telemetry server itself is listening on port 25555.
- **Phone cannot open the page:** confirm both devices are on the same Wi-Fi, use the PC's LAN IPv4 address (not `localhost`), and allow the Python server through the private-network firewall.
- **Custom telemetry port:** run `python server.py --telemetry-port PORT`. To use another web port, add `--port PORT` and visit that port on the phone.
- **GitHub Pages:** the PWA can be browsed/installed from HTTPS, but browsers generally block a secure hosted page from directly calling an HTTP telemetry server on your LAN. For live telemetry, use the LAN bridge instructions above.

## Security and scope

The bridge is a small local-network development server, not a hardened public web server. It serves files from this project directory and proxies only the fixed ETS2/ATS telemetry routes. Keep it on a trusted network and stop it when you are done. The app reads telemetry; it does not control the game or provide turn-by-turn routing beyond the navigation data supplied by the simulator.
