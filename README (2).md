# Python UART Test Automation Framework

A lightweight, production-inspired Python framework for automating firmware validation over UART. Built from real embedded engineering experience — the same kind of tooling used to cut manual QA overhead by 60% on STM32 and ESP32 platforms.

---

## What This Project Does

Connects to an embedded target over a serial port, sends CLI commands, reads responses, validates results, and generates a JSON test report — all automatically.

```
[PASS] TC_001 Device Ping        | CMD: ping       | Response: pong
[PASS] TC_002 Firmware Version   | CMD: version    | Response: v1.2.0
[PASS] TC_003 System Status      | CMD: status     | Response: system ready
[FAIL] TC_004 Sensor Read        | CMD: sensor read| Response: timeout
[PASS] TC_005 LED ON             | CMD: led on     | Response: ok
...

============================================================
  TEST SUMMARY
============================================================
  Total    : 10
  Passed   : 9
  Failed   : 1
  Pass Rate: 90.0%
============================================================
```

---

## Features

- **Serial connection management** — auto open/close with error handling
- **Command send & response read** — with configurable timeout
- **Keyword-based pass/fail validation** — flexible, firmware-agnostic
- **Colored terminal output** — green PASS, red FAIL
- **Automatic logging** — every run saved to `logs/` directory
- **JSON test reports** — saved to `reports/` directory
- **Buffer flushing** — clears stale data before each test run
- **Port listing** — discover available COM ports easily

---

## Project Structure

```
uart-test-automation/
├── uart_test.py        # Core framework — connection, send, read, report
├── test_cases.py       # Test cases — customize for your firmware CLI
├── requirements.txt    # Python dependencies
├── logs/               # Auto-created — UART session logs
├── reports/            # Auto-created — JSON test reports
└── README.md           # This file
```

---

## Test Cases Included

| Test ID | Command | Expected | What It Validates |
|---------|---------|----------|-------------------|
| TC_001 | `ping` | `pong` | Device is alive |
| TC_002 | `version` | `v1.` | Correct firmware version |
| TC_003 | `status` | `ready` | System in ready state |
| TC_004 | `sensor read` | `sensor` | Sensor returning data |
| TC_005 | `led on` | `ok` | LED control works |
| TC_006 | `led off` | `ok` | LED control works |
| TC_007 | `mem` | `heap` | Memory report available |
| TC_008 | `tasks` | `running` | FreeRTOS tasks running |
| TC_009 | `xyzinvalidcmd` | `error` | Invalid command handling |
| TC_010 | `reset` + `ping` | `pong` | Reset recovery works |

---

## How to Use

### Install dependencies
```bash
pip install -r requirements.txt
```

### List available serial ports
```bash
python uart_test.py --list
```

### Run tests (Windows)
```bash
python uart_test.py --port COM3 --baud 115200
```

### Run tests (Linux/Mac)
```bash
python uart_test.py --port /dev/ttyUSB0 --baud 115200
```

### Run tests and generate JSON report
```bash
python uart_test.py --port COM3 --baud 115200 --report
```

---

## Customizing for Your Firmware

Edit `test_cases.py` to match your firmware's CLI commands:

```python
fw.run_test(
    test_name        = "TC_011 ADC Read",
    command          = "adc read ch0",
    expected_keyword = "voltage"
)
```

Each test needs:
- `test_name` — unique label for logging
- `command` — string sent over UART
- `expected_keyword` — string to look for in response

---

## Sample JSON Report

```json
{
    "report_time": "2026-04-03T10:30:00",
    "port": "COM3",
    "baud_rate": 115200,
    "total_tests": 10,
    "passed": 9,
    "failed": 1,
    "pass_rate": "90.0%",
    "results": [
        {
            "test_name": "TC_001 Device Ping",
            "command": "ping",
            "expected_keyword": "pong",
            "response": "pong",
            "status": "PASS",
            "timestamp": "2026-04-03T10:30:01"
        }
    ]
}
```

---

## Hardware Setup

```
STM32 / ESP32 Board
      |
   UART TX (PA2) ────────► USB-to-UART Adapter ────► PC COM Port
   UART RX (PA3) ◄──────── USB-to-UART Adapter
      GND ─────────────────────────────────────────► GND
```

- Baud rate: **115200** (default, configurable)
- Format: **8N1** (8 data bits, no parity, 1 stop bit)

---

## Author

**Ram Yalamati** — Embedded Software Engineer
- 🔗 [LinkedIn](https://www.linkedin.com/in/ram-yalamati-820132267/)
- 📧 Ramyalamati8@gmail.com
- 📍 Lombard, IL

---

## License

MIT License — free to use, modify, and distribute with attribution.
