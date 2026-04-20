import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime
#   Calendar Filter - Server

#   A simple HTTP server that fetches a calendar feed, 
#   filters events based on a specified string, and serves the filtered calendar.


# External dependencies
try:
    from icalendar import Calendar
    import requests
except ImportError:
    print("Missing dependencies. Install them with:")
    print("  pip install icalendar requests")
    sys.exit(1)

# Configuration
CALENDAR_URL = "your iCal feed URL here"  # Replace with your calendar feed URL
FILTER = "your filter string here"  # Replace with the string you want to filter events by
PORT = 8042 
REFRESH_INTERVAL = 86400  # 24 hours

# Function to print logs/errors with timestamps for easier debugging
def log(message):
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")
    
# Fetch and filter the calendar feed
def fetch_and_filter() -> bytes:
        # Get the calendar feed, 30 second timeout so it doesn't hang indefinitely
        log("Fetching calendar feed...")
        try:
            response = requests.get(CALENDAR_URL, timeout=30)
            response.raise_for_status()
        except Exception as e:
            log(f"Failed to fetch calendar: {e}")
            raise

        # Parse the calendar feed into an icalendar object
        cal = Calendar.from_ical(response.content)
        # Create a new empty calendar
        filtered_calendar = Calendar()

        # Copy calendar metadata to the new calendar
        for key, value in cal.items():
            filtered_calendar.add(key, value)
        log("Calendar feed parsed successfully.")
        
        # Loop through original calendar and add timezones + events that match the filter to the new calendar
        for component in cal.walk():
            if component.name == "VTIMEZONE":
                filtered_calendar.add_component(component)
            elif component.name == "VEVENT":
                if FILTER in str(component.get("SUMMARY", "")):
                    filtered_calendar.add_component(component)

        return filtered_calendar.to_ical()


# HTTP request handler
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Only respond to requests for the filtered calendar endpoint
        if self.path in ("/filtered_calendar.ics"):
            try:
                # Fetch and filter the calendar feed, then serve it with appropriate headers
                data = fetch_and_filter()
                self.send_response(200)
                self.send_header("Content-Type", "text/calendar; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            # Catch errors from fetching or processing the calendar feed
            except Exception as e:
                log(f"Error: {e}")
                self.send_error(502, f"Failed to fetch calendar feed: {e}")
        # Respond with 404 for any other paths
        else:
            self.send_error(404)

# Main function
def main():
    # Create and start the HTTP server
    server = HTTPServer(("127.0.0.1", PORT), Handler)
    # Print info + instructions
    log(f"Server running at http://localhost:{PORT}/filtered_calendar.ics")
    log(f"  -> Copy the URL above into Apple Calendar: File > New Calendar Subscription")
    log(f"  -> Only events containing '{FILTER}' will appear")
    log(f"  -> Closing this terminal stops the server and Apple Calendar won't refresh")
    log("Press Ctrl+C to stop.\n")

    # Start the server and keep it running until interrupted
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log("Shutting down calendar filter server...")
        server.server_close()


if __name__ == "__main__":
    main()
