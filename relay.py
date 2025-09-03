import time
import gpiod
import subprocess

def detect_available_chips():
    """Detects available GPIO chips on the system"""
    try:
        result = subprocess.run(['gpiodetect'], capture_output=True, text=True)
        print("Available GPIO chips:")
        print(result.stdout)
        return True
    except FileNotFoundError:
        print("gpiodetect utility not found. Please install libgpiod-utils:")
        print("sudo apt install libgpiod-utils")
        return False

def test_gpio_pins():
    """Tests all GPIO pins to detect connected devices"""
    # Typically gpiochip4 on Raspberry Pi 5
    chip_name = 'gpiochip4'
    
    try:
        # Get chip information
        chip = gpiod.Chip(chip_name)
        print(f"Using chip: {chip_name}")
        print(f"Name: {chip.get_name()}")
        print(f"Label: {chip.get_label()}")
        print(f"Number of lines: {chip.num_lines()}")
        
        # Get all available lines
        all_lines = list(range(chip.num_lines()))
        
        # List to store working pins
        working_pins = []
        
        print("\nStarting pin testing...")
        
        # Test each pin
        for pin in all_lines:
            try:
                # Try to access the pin
                line = chip.get_line(pin)
                
                # Try to configure pin as output
                line.request(consumer=f"test_pin_{pin}", type=gpiod.LINE_REQ_DIR_OUT)
                
                # Try to toggle the pin
                line.set_value(1)
                time.sleep(0.1)  # Short delay
                line.set_value(0)
                
                # If we reached here without errors, the pin is working
                working_pins.append(pin)
                print(f"GPIO pin {pin} - WORKING")
                
                # Release the line
                line.release()
                
            except Exception as e:
                # Pin is not available or busy
                print(f"GPIO pin {pin} - unavailable ({str(e)})")
        
        print(f"\nFound working pins: {len(working_pins)}")
        print("Working pins:", working_pins)
        
        # Run devices on working pins
        if working_pins:
            print("\nRunning devices on working pins for 10 seconds...")
            run_devices_on_pins(chip, working_pins)
        
        # Close the chip
        chip.close()
        
    except Exception as e:
        print(f"Error working with chip {chip_name}: {str(e)}")

def run_devices_on_pins(chip, pins):
    """Runs devices on specified pins for 10 seconds"""
    try:
        # Get lines for all working pins
        lines = chip.get_lines(pins)
        
        # Configure lines as outputs
        lines.request(consumer="run_devices", type=gpiod.LINE_REQ_DIR_OUT)
        
        # Turn on all devices
        lines.set_values([1] * len(pins))
        print("All devices turned on")
        
        # Wait for 10 seconds
        for i in range(10, 0, -1):
            print(f"Time remaining: {i} seconds")
            time.sleep(1)
        
        # Turn off all devices
        lines.set_values([0] * len(pins))
        print("All devices turned off")
        
        # Release lines
        lines.release()
        
    except Exception as e:
        print(f"Error running devices: {str(e)}")

if __name__ == "__main__":
    print("=== GPIO Pin Testing for Raspberry Pi 5 ===")
    
    # First detect available chips
    if detect_available_chips():
        # Then test pins
        test_gpio_pins()
    
    print("\n=== Testing completed ===")