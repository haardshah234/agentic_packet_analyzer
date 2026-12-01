
import json
import threading
import webbrowser

from pathlib import Path
from queue import Queue
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .generate_html import generate_html
from packet_analyzer.fetch_testcases import fetch_testcases

testcases_relative_filepath = "jsons/testcases.json"
project_root = Path(__file__).parent.parent
testcases_filepath = project_root / testcases_relative_filepath

def start_server(packet_definitions: list[dict]):

    """
    Start a local HTTP server that provides the testcase configuration interface.

    Generates the HTML testcase form using the supplied packet definitions
    and starts a multithreaded HTTP server on 127.0.0.1:2304.

    The server handles:
        - GET /: Serves the generated testcase configuration page.
        - POST /run: Receives submitted testcase values, validates the
          basic JSON structure, saves the values to testcases.json,
          and signals the waiting analyzer through a thread-safe queue.

    Args:
        packet_definitions (list[dict]): List of packet definitions
            used to generate the testcase configuration interface.

    Returns:
        tuple: A tuple containing:
            - ThreadingHTTPServer: The running local HTTP server instance.
            - queue.Queue: Queue used to notify the analyzer when
              testcase submission has been completed.

    Side Effects:
        - Generates the HTML testcase interface.
        - Starts a background server thread.
        - Opens the testcase interface in the default web browser.
        - Creates or overwrites jsons/testcases.json when testcases
          are submitted.
        - Prints HTTP error responses for unsupported request paths.

    Notes:
        - The server listens only on the local loopback address.
        - The server uses ThreadingHTTPServer to handle requests
          through separate threads.
        - Submitted testcase data must be a JSON object.
        - The queue notification occurs after the testcase file
          has been successfully saved.
        - The server is not shut down inside this function.
          Its lifecycle is handled by wait_for_testcase_submission().
    """

    testcase_queue = Queue()

    # Save testcases.json in the current working directory.

    html_page = generate_html(packet_definitions)

    class RequestHandler(BaseHTTPRequestHandler):

        def do_GET(self):

            if self.path != "/":
                self.send_error(404)
                return

            response = html_page.encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()

            self.wfile.write(response)

        def do_POST(self):

            if self.path != "/run":
                self.send_error(404)
                return

            try:

                content_length = int(self.headers.get("Content-Length", 0))
                request_body = self.rfile.read(content_length)

                testcase_data = json.loads(request_body.decode("utf-8"))

                if not isinstance(testcase_data, dict):
                    raise ValueError("Invalid testcase JSON structure.")

                # Save the JSON dictionary to testcases.json.
                testcases_filepath.write_text(
                    json.dumps(testcase_data, indent=4),
                    encoding="utf-8"
                )

                # Notify the analyzer that the file has been saved.
                testcase_queue.put(True)

                response = {
                    "success": True,
                    "message": "Testcases saved successfully."
                }

                response_body = json.dumps(response).encode("utf-8")

                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(response_body)))
                self.end_headers()

                self.wfile.write(response_body)

            except Exception as error:

                response_body = json.dumps({
                    "success": False,
                    "message": str(error)
                }).encode("utf-8")

                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(response_body)))
                self.end_headers()

                self.wfile.write(response_body)

        def log_message(self, format, *args):
            pass

    server = ThreadingHTTPServer(
        ("127.0.0.1", 2304),
        RequestHandler
    )

    server_thread = threading.Thread(
        target=server.serve_forever,
        daemon=True
    )

    server_thread.start()

    webbrowser.open("http://127.0.0.1:2304")

    return server, testcase_queue


def wait_for_testcase_submission(server, testcase_queue):

    """
    Wait for testcase submission and retrieve the saved expected values.

    Blocks until a notification is received through the testcase queue.
    Once notified, loads the submitted testcase values from testcases.json
    using fetch_testcases() and returns them to the packet analyzer.

    Shuts down and closes the HTTP server after submission or interruption.

    Args:
        server (ThreadingHTTPServer): Running local testcase HTTP server.
        testcase_queue (queue.Queue): Queue used to receive notification
            that testcase submission has been completed.

    Returns:
        dict | None: Dictionary containing the submitted expected testcase
            values, or None if execution is interrupted using Ctrl+C.

    Side Effects:
        - Prints a waiting message while awaiting submission.
        - Prints a success message after loading the testcases.
        - Prints an interruption message if KeyboardInterrupt occurs.
        - Shuts down and closes the HTTP server in the finally block.

    Notes:
        - Uses a blocking queue operation to wait for submission.
        - Loads testcase data only after receiving the queue notification.
        - Server shutdown occurs regardless of whether submission succeeds
          or execution is interrupted.
    """

    try:
        print("Waiting for testcase submission...")
        print("If you accidentally closed the window, you can open the same form again in any browser by going to localhost:2304")

        testcase_queue.get()

        expected_testcases = fetch_testcases()

        print("Testcases loaded successfully!")
        return expected_testcases

    except KeyboardInterrupt:
        print("Stopped by user.")
        return None

    finally:
        server.shutdown()
        server.server_close()