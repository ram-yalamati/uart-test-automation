"""
test_cases.py
-------------
UART Test Cases for Embedded Target
Author : Ram Yalamati

Description:
    Defines individual test cases for validating embedded firmware
    over UART. Each test sends a command and checks the response
    for an expected keyword.

    Customize these test cases to match your firmware's CLI commands.
"""

import time


def run_all_tests(fw):
    """
    Run all UART test cases against the embedded target.
    fw: UARTTestFramework instance
    """

    print("\n" + "=" * 60)
    print("  UART FIRMWARE TEST SUITE")
    print("=" * 60 + "\n")

    # Flush any stale data before starting
    fw.flush_buffer()
    time.sleep(0.2)

    # ----------------------------------------------------------
    # Test 1: Device Ping / Heartbeat
    # Verify the device is alive and responding
    # ----------------------------------------------------------
    fw.run_test(
        test_name        = "TC_001 Device Ping",
        command          = "ping",
        expected_keyword = "pong"
    )

    # ----------------------------------------------------------
    # Test 2: Firmware Version Check
    # Confirm correct firmware version is running
    # ----------------------------------------------------------
    fw.run_test(
        test_name        = "TC_002 Firmware Version",
        command          = "version",
        expected_keyword = "v1."
    )

    # ----------------------------------------------------------
    # Test 3: System Status
    # Check system is in READY state
    # ----------------------------------------------------------
    fw.run_test(
        test_name        = "TC_003 System Status",
        command          = "status",
        expected_keyword = "ready"
    )

    # ----------------------------------------------------------
    # Test 4: Sensor Read
    # Verify sensor returns a numeric value
    # ----------------------------------------------------------
    fw.run_test(
        test_name        = "TC_004 Sensor Read",
        command          = "sensor read",
        expected_keyword = "sensor"
    )

    # ----------------------------------------------------------
    # Test 5: LED Control - ON
    # Confirm LED turns on successfully
    # ----------------------------------------------------------
    fw.run_test(
        test_name        = "TC_005 LED ON",
        command          = "led on",
        expected_keyword = "ok"
    )

    # ----------------------------------------------------------
    # Test 6: LED Control - OFF
    # Confirm LED turns off successfully
    # ----------------------------------------------------------
    fw.run_test(
        test_name        = "TC_006 LED OFF",
        command          = "led off",
        expected_keyword = "ok"
    )

    # ----------------------------------------------------------
    # Test 7: Memory Usage Report
    # Check free heap memory is reported
    # ----------------------------------------------------------
    fw.run_test(
        test_name        = "TC_007 Memory Report",
        command          = "mem",
        expected_keyword = "heap"
    )

    # ----------------------------------------------------------
    # Test 8: RTOS Task List
    # Verify FreeRTOS tasks are running
    # ----------------------------------------------------------
    fw.run_test(
        test_name        = "TC_008 RTOS Task List",
        command          = "tasks",
        expected_keyword = "running"
    )

    # ----------------------------------------------------------
    # Test 9: Invalid Command Handling
    # Verify firmware gracefully handles unknown commands
    # ----------------------------------------------------------
    fw.run_test(
        test_name        = "TC_009 Invalid Command",
        command          = "xyzinvalidcmd",
        expected_keyword = "error"
    )

    # ----------------------------------------------------------
    # Test 10: System Reset
    # Verify device resets and comes back up cleanly
    # ----------------------------------------------------------
    fw.send_command("reset")
    time.sleep(2.0)   # Wait for device to reboot
    fw.run_test(
        test_name        = "TC_010 System Reset Recovery",
        command          = "ping",
        expected_keyword = "pong"
    )

    print("\nAll test cases completed.\n")
