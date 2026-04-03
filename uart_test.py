"""
uart_test.py
------------
UART Test Automation Framework for Embedded Systems
Author : Ram Yalamati
Description:
    A Python-based UART test automation framework for embedded targets.
    Supports sending commands, reading responses, logging results, and
    generating test reports. Designed for use with STM32, ESP32, and
    other UART-capable microcontrollers.

Usage:
    python uart_test.py --port COM3 --baud 115200
    python uart_test.py --port /dev/ttyUSB0 --baud 115200 --report

Dependencies:
    pip install pyserial colorama
"""

import serial
import serial.tools.list_ports
import time
import argparse
import logging
import json
import os
from datetime import datetime
from colorama import Fore, Style, init

# Initialize colorama for colored terminal output
init(autoreset=True)

# -----------------------------------------------------------
# Configuration
# -----------------------------------------------------------
DEFAULT_BAUD      = 115200
DEFAULT_TIMEOUT   = 2       # seconds
LOG_DIR           = "logs"
REPORT_DIR        = "reports"

# -----------------------------------------------------------
# Logger setup
# -----------------------------------------------------------
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

log_filename = os.path.join(LOG_DIR, f"uart_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# -----------------------------------------------------------
# UARTTestFramework Class
# -----------------------------------------------------------
class UARTTestFramework:
    """
    Core UART test automation class.
    Handles connection, command sending, response parsing,
    result logging, and report generation.
    """

    def __init__(self, port, baud=DEFAULT_BAUD, timeout=DEFAULT_TIMEOUT):
        self.port        = port
        self.baud        = baud
        self.timeout     = timeout
        self.serial_conn = None
        self.results     = []

    def connect(self):
        """Open the serial connection to the target device."""
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baud,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=self.timeout
            )
            time.sleep(0.5)  # Allow device to settle after connection
            logger.info(f"Connected to {self.port} at {self.baud} baud")
            return True
        except serial.SerialException as e:
            logger.error(f"Failed to connect to {self.port}: {e}")
            return False

    def disconnect(self):
        """Close the serial connection."""
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()
            logger.info("Serial connection closed")

    def send_command(self, command, delay=0.1):
        """
        Send a command string over UART.
        Appends carriage return + newline as terminator.
        """
        if not self.serial_conn or not self.serial_conn.is_open:
            logger.error("Serial port not open")
            return False
        try:
            cmd = f"{command}\r\n".encode("utf-8")
            self.serial_conn.write(cmd)
            self.serial_conn.flush()
            time.sleep(delay)
            logger.debug(f"Sent: {command}")
            return True
        except serial.SerialException as e:
            logger.error(f"Failed to send command '{command}': {e}")
            return False

    def read_response(self, expected_lines=1, timeout=None):
        """
        Read response lines from UART.
        Returns list of decoded response strings.
        """
        timeout    = timeout or self.timeout
        responses  = []
        start_time = time.time()

        while len(responses) < expected_lines:
            if time.time() - start_time > timeout:
                logger.warning("Read timeout — no more data from device")
                break
            if self.serial_conn.in_waiting > 0:
                line = self.serial_conn.readline().decode("utf-8", errors="replace").strip()
                if line:
                    responses.append(line)
                    logger.debug(f"Received: {line}")

        return responses

    def run_test(self, test_name, command, expected_keyword, timeout=None):
        """
        Execute a single test case:
        - Send command
        - Read response
        - Check for expected keyword in response
        - Log pass/fail result
        """
        logger.info(f"Running test: {test_name}")
        self.send_command(command)
        responses = self.read_response(timeout=timeout)
        response_str = " ".join(responses)

        passed = expected_keyword.lower() in response_str.lower()

        result = {
            "test_name"        : test_name,
            "command"          : command,
            "expected_keyword" : expected_keyword,
            "response"         : response_str,
            "status"           : "PASS" if passed else "FAIL",
            "timestamp"        : datetime.now().isoformat()
        }

        self.results.append(result)
        self._print_result(result)
        return passed

    def flush_buffer(self):
        """Clear any stale data in the serial input buffer."""
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.reset_input_buffer()
            logger.debug("Input buffer flushed")

    def generate_report(self):
        """
        Generate a JSON test report summarizing all results.
        Saved to the reports/ directory.
        """
        total  = len(self.results)
        passed = sum(1 for r in self.results if r["status"] == "PASS")
        failed = total - passed

        report = {
            "report_time"  : datetime.now().isoformat(),
            "port"         : self.port,
            "baud_rate"    : self.baud,
            "total_tests"  : total,
            "passed"       : passed,
            "failed"       : failed,
            "pass_rate"    : f"{(passed / total * 100):.1f}%" if total > 0 else "N/A",
            "results"      : self.results
        }

        report_file = os.path.join(
            REPORT_DIR,
            f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )

        with open(report_file, "w") as f:
            json.dump(report, f, indent=4)

        logger.info(f"Report saved to {report_file}")
        self._print_summary(passed, failed, total)
        return report_file

    def _print_result(self, result):
        """Print colored pass/fail result to terminal."""
        status_color = Fore.GREEN if result["status"] == "PASS" else Fore.RED
        print(
            f"{status_color}[{result['status']}]{Style.RESET_ALL} "
            f"{result['test_name']} | "
            f"CMD: {result['command']} | "
            f"Response: {result['response']}"
        )

    def _print_summary(self, passed, failed, total):
        """Print final test summary to terminal."""
        print("\n" + "=" * 60)
        print(f"  TEST SUMMARY")
        print("=" * 60)
        print(f"  Total  : {total}")
        print(f"  {Fore.GREEN}Passed : {passed}{Style.RESET_ALL}")
        print(f"  {Fore.RED}Failed : {failed}{Style.RESET_ALL}")
        print(f"  Pass Rate: {(passed / total * 100):.1f}%" if total > 0 else "  Pass Rate: N/A")
        print("=" * 60 + "\n")


# -----------------------------------------------------------
# List available COM ports helper
# -----------------------------------------------------------
def list_ports():
    """Print all available serial ports on the system."""
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("No serial ports found.")
    else:
        print("Available serial ports:")
        for p in ports:
            print(f"  {p.device} — {p.description}")


# -----------------------------------------------------------
# Entry Point
# -----------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="UART Test Automation Framework")
    parser.add_argument("--port",   type=str, help="Serial port (e.g. COM3 or /dev/ttyUSB0)")
    parser.add_argument("--baud",   type=int, default=DEFAULT_BAUD, help="Baud rate (default: 115200)")
    parser.add_argument("--report", action="store_true", help="Generate JSON report after tests")
    parser.add_argument("--list",   action="store_true", help="List available serial ports")
    args = parser.parse_args()

    if args.list:
        list_ports()
        return

    if not args.port:
        parser.print_help()
        return

    # Import and run test cases
    from test_cases import run_all_tests

    framework = UARTTestFramework(port=args.port, baud=args.baud)

    if not framework.connect():
        logger.error("Could not connect. Check port and baud rate.")
        return

    try:
        run_all_tests(framework)
    finally:
        if args.report:
            framework.generate_report()
        framework.disconnect()


if __name__ == "__main__":
    main()
