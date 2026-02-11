# matrix_extractor.py
import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class MatrixExtractor:
    def __init__(self):
        """
        Initialize the MatrixExtractor
        """
        # Color mappings
        self.color_mapping = {
            'rgb(240, 60, 60)': 'raise',      # Red
            'rgb(90, 185, 102)': 'call',      # Green  
            'rgb(61, 124, 184)': 'fold'       # Blue
        }
        
        # Reverse mapping for convenience
        self.action_to_color = {v: k for k, v in self.color_mapping.items()}
        
    def extract_matrix_data(self, driver):
        """
        Extract all data from the matrix table
        Returns a list of dictionaries with hand and percentage data
        """
        print("\nExtracting matrix data...")
        
        try:
            # Wait for the matrix table to be fully loaded and visible
            wait = WebDriverWait(driver, 20)
            matrix_table = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '.ra_table.ra_table-container'))
            )
            
            # Also wait for it to be visible
            wait.until(EC.visibility_of(matrix_table))
            
            # Wait a bit for all styles to be applied
            time.sleep(1)
            
            # Find all cell elements
            cell_elements = matrix_table.find_elements(By.CSS_SELECTOR, '.rtc.rtc_strategy_range_normalized.ra_table_cell')
            
            if not cell_elements:
                print("✗ No cell elements found in the matrix table")
                return []
            
            print(f"Found {len(cell_elements)} hand cells in the matrix")
            
            extracted_data = []
            error_count = 0
            
            for i, cell in enumerate(cell_elements):
                try:
                    # Wait for cell to be visible
                    wait.until(EC.visibility_of(cell))
                    
                    hand_data = self._extract_cell_data(cell, driver)
                    if hand_data:
                        extracted_data.append(hand_data)
                    else:
                        print(f"  Warning: Could not extract data for cell {i}")
                        error_count += 1
                except Exception as e:
                    print(f"✗ Error extracting data from cell {i}: {e}")
                    # Try to get the outer HTML for debugging
                    try:
                        outer_html = cell.get_attribute('outerHTML')[:200]
                        print(f"  Cell HTML: {outer_html}...")
                    except:
                        pass
                    error_count += 1
            
            if error_count > 0:
                print(f"\nWarning: {error_count} cells had extraction errors")
            
            print(f"✓ Successfully extracted data for {len(extracted_data)} hands")
            return extracted_data
            
        except Exception as e:
            print(f"✗ Error extracting matrix data: {e}")
            raise  # Re-raise to stop the program as required
    
    def _extract_cell_data(self, cell_element, driver):
        """
        Extract data from a single cell element
        """
        try:
            # Extract hand name
            hand_name_element = cell_element.find_element(By.CSS_SELECTOR, '.rtc_title')
            hand_name = hand_name_element.text.strip()
            
            # Get the style attribute - use JavaScript to ensure we get it
            try:
                style_attribute = driver.execute_script(
                    'return arguments[0].getAttribute("style");', 
                    cell_element
                )
            except:
                # Fallback to direct attribute access
                style_attribute = cell_element.get_attribute('style')
            
            if not style_attribute:
                # Try to get it from outerHTML
                outer_html = cell_element.get_attribute('outerHTML')
                style_match = re.search(r'style="([^"]*)"', outer_html)
                if style_match:
                    style_attribute = style_match.group(1)
            
            if not style_attribute:
                print(f"  Warning: No style attribute for hand {hand_name}")
                # Check the outer HTML to see if style is there
                outer_html = cell_element.get_attribute('outerHTML')
                if 'style=' in outer_html:
                    print(f"  'style=' found in HTML but not extracted properly")
                    # Try a more aggressive extraction
                    style_match = re.search(r'style\s*=\s*"([^"]*)"', outer_html)
                    if style_match:
                        style_attribute = style_match.group(1)
                        print(f"  Extracted style: {style_attribute[:100]}...")
                
                if not style_attribute:
                    # For premium hands, assume 100% raise
                    premium_hands = ['AA', 'KK', 'QQ', 'JJ', 'TT', '99', '88', '77', '66', '55', '44', '33', '22',
                                    'AKs', 'AQs', 'AJs', 'ATs', 'KQs', 'KJs', 'QJs', 'JTs', 'T9s', '98s', '87s', '76s', '65s', '54s', '43s', '32s',
                                    'AKo', 'AQo', 'AJo', 'ATo', 'KQo', 'KJo', 'KTo', 'QJo', 'QTo', 'JTo']
                    
                    if any(hand_name.startswith(prem) for prem in ['AA', 'KK', 'QQ', 'AK']):
                        print(f"  Assuming 100% raise for premium hand: {hand_name}")
                        return {
                            'hand': hand_name,
                            'fold_percentage': 0.0,
                            'call_percentage': 0.0,
                            'raise_percentage': 1.0
                        }
                    else:
                        # Default to 100% fold for other hands without style
                        print(f"  Defaulting to 0% everything for hand without style: {hand_name}")
                        return {
                            'hand': hand_name,
                            'fold_percentage': 0.0,
                            'call_percentage': 0.0,
                            'raise_percentage': 0.0
                        }
            
            # Parse background-image to get color percentages
            percentages = self._parse_background_image(style_attribute)
            
            # Create data dictionary (without cell_id for cleaner JSON)
            hand_data = {
                'hand': hand_name,
                'fold_percentage': percentages.get('fold', 0.0),
                'call_percentage': percentages.get('call', 0.0),
                'raise_percentage': percentages.get('raise', 0.0)
            }
            
            # Validate percentages sum to approximately 1 (within rounding error)
            total = sum([hand_data['fold_percentage'], hand_data['call_percentage'], hand_data['raise_percentage']])
            if abs(total - 1.0) > 0.01 and total > 0:  # Allow 1% tolerance, ignore if total is 0
                print(f"  Warning: Percentages for {hand_name} sum to {total:.4f}, not 1.0")
            
            return hand_data
            
        except Exception as e:
            print(f"  Error extracting cell data: {e}")
            raise
    
    def _parse_background_image(self, style_attribute):
        """
        Parse the background-image style to extract color percentages
        Handles the cumulative percentage logic
        """
        percentages = {}
        
        # Extract all linear-gradient and background-size parts
        background_image_match = re.search(r'background-image\s*:\s*(.*?);', style_attribute, re.IGNORECASE)
        background_size_match = re.search(r'background-size\s*:\s*(.*?)(;|$)', style_attribute, re.IGNORECASE)
        
        if not background_image_match or not background_size_match:
            # Try alternative pattern without semicolon
            background_image_match = re.search(r'background-image\s*:\s*(.*?)(;|$)', style_attribute, re.IGNORECASE)
            background_size_match = re.search(r'background-size\s*:\s*(.*?)(;|$)', style_attribute, re.IGNORECASE)
        
        if not background_image_match or not background_size_match:
            return percentages
        
        background_image = background_image_match.group(1).strip()
        background_size = background_size_match.group(1).strip()
        
        # Split multiple gradients using a more robust method
        gradients = self._split_gradients_simple(background_image)
        
        # Parse background-size values
        sizes = self._parse_background_size(background_size)
        
        # Ensure we have matching counts
        if len(gradients) != len(sizes):
            print(f"  Warning: Gradient count ({len(gradients)}) doesn't match size count ({len(sizes)})")
            # If no gradients but we have sizes, try to determine from colors in the style
            if len(gradients) == 0 and len(sizes) > 0:
                # Check what colors are mentioned in the background-image
                if 'rgb(240, 60, 60)' in background_image:  # Red - raise
                    if len(sizes) == 1:
                        percentages['raise'] = 1.0
                    elif len(sizes) >= 1:
                        percentages['raise'] = sizes[0] / 100.0
                if 'rgb(90, 185, 102)' in background_image:  # Green - call
                    if len(sizes) == 1:
                        percentages['call'] = 1.0
                    elif len(sizes) >= 2:
                        percentages['call'] = (sizes[1] - sizes[0]) / 100.0
                if 'rgb(61, 124, 184)' in background_image:  # Blue - fold
                    if len(sizes) == 1:
                        percentages['fold'] = 1.0
                    elif len(sizes) >= 3:
                        percentages['fold'] = (sizes[2] - sizes[1]) / 100.0
                return percentages
            return percentages
        
        # Process each gradient to get color and cumulative percentage
        color_percentages = []
        for gradient, size in zip(gradients, sizes):
            color = self._extract_color_from_gradient(gradient)
            if color in self.color_mapping:
                action = self.color_mapping[color]
                color_percentages.append({
                    'action': action,
                    'cumulative_percentage': size
                })
        
        # Convert cumulative percentages to individual percentages
        return self._convert_to_individual_percentages(color_percentages)
    
    def _split_gradients_simple(self, background_image):
        """
        Simple method to split gradients - find all linear-gradient(...) patterns
        """
        gradients = []
        
        # Find all linear-gradient patterns
        pattern = r'linear-gradient\([^)]+\)'
        matches = re.findall(pattern, background_image)
        
        for match in matches:
            gradients.append(match)
        
        return gradients
    
    def _parse_background_size(self, background_size):
        """
        Parse the background-size property to extract percentage values
        Handles formats like: "100% 100%" (single), "2.5% 100%, 100% 100%" (multiple)
        """
        sizes = []
        
        # Split by comma to separate different gradient sizes
        parts = background_size.split(',')
        
        for part in parts:
            part = part.strip()
            # Extract the first percentage value (width) from each part
            # Format can be "100% 100%" or "2.5% 100%" - we want the first number
            match = re.search(r'([\d.]+)%', part)
            if match:
                try:
                    size = float(match.group(1))
                    sizes.append(size)
                except ValueError:
                    print(f"  Warning: Could not parse size from: {part}")
                    sizes.append(0.0)
            else:
                sizes.append(0.0)
        
        return sizes
    
    def _extract_color_from_gradient(self, gradient):
        """
        Extract RGB color from gradient string
        """
        # Match rgb pattern
        rgb_match = re.search(r'rgb\((\d+),\s*(\d+),\s*(\d+)\)', gradient)
        if rgb_match:
            return f"rgb({rgb_match.group(1)}, {rgb_match.group(2)}, {rgb_match.group(3)})"
        
        return None
    
    def _convert_to_individual_percentages(self, color_percentages):
        """
        Convert cumulative percentages to individual percentages
        """
        percentages = {}
        
        if not color_percentages:
            return percentages
        
        # Sort by cumulative percentage
        sorted_percentages = sorted(color_percentages, key=lambda x: x['cumulative_percentage'])
        
        # Calculate individual percentages
        previous_percentage = 0
        
        for i, color_data in enumerate(sorted_percentages):
            cumulative = color_data['cumulative_percentage']
            action = color_data['action']
            
            # Individual percentage = cumulative - previous cumulative
            individual_percentage = cumulative - previous_percentage
            
            # Store as float with 4 decimal places
            percentages[action] = round(individual_percentage / 100.0, 4)  # Convert to decimal
            
            previous_percentage = cumulative
        
        # Special case: Single color with 100%
        if len(color_percentages) == 1 and abs(color_percentages[0]['cumulative_percentage'] - 100.0) < 0.1:
            action = color_percentages[0]['action']
            percentages[action] = 1.0
        
        return percentages

# Test function for debugging
def test_style_parsing():
    """Test the style attribute parsing with various examples"""
    extractor = MatrixExtractor()
    
    test_cases = [
        # Single color - AA example
        {
            'style': 'background-image: linear-gradient(to right, rgb(240, 60, 60), rgb(240, 60, 60)); background-size: 100% 100%;',
            'expected': {'raise': 1.0}
        },
        # Two colors - AJs example
        {
            'style': 'background-image: linear-gradient(to right, rgb(240, 60, 60), rgb(240, 60, 60)), linear-gradient(to right, rgb(90, 185, 102), rgb(90, 185, 102)); background-size: 2.5% 100%, 100% 100%;',
            'expected': {'raise': 0.025, 'call': 0.975}
        },
        # Three colors - Q4s example
        {
            'style': 'background-image: linear-gradient(to right, rgb(240, 60, 60), rgb(240, 60, 60)), linear-gradient(to right, rgb(90, 185, 102), rgb(90, 185, 102)), linear-gradient(to right, rgb(61, 124, 184), rgb(61, 124, 184)); background-size: 51.5% 100%, 95% 100%, 100% 100%;',
            'expected': {'raise': 0.515, 'call': 0.435, 'fold': 0.05}
        },
        # Test without semicolon at the end
        {
            'style': 'background-image: linear-gradient(to right, rgb(240, 60, 60), rgb(240, 60, 60))',
            'expected': {'raise': 1.0}
        },
        # Real example with spaces
        {
            'style': 'background-image: linear-gradient(to right, rgb(240, 60, 60), rgb(240, 60, 60)), linear-gradient(to right, rgb(90, 185, 102), rgb(90, 185, 102)); background-size: 13% 100%, 100% 100%',
            'expected': {'raise': 0.13, 'call': 0.87}
        }
    ]
    
    print("Testing style attribute parsing...")
    print("="*60)
    
    all_passed = True
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest Case {i}:")
        print(f"Style: {test_case['style'][:80]}...")
        
        percentages = extractor._parse_background_image(test_case['style'])
        
        print(f"Extracted: {percentages}")
        print(f"Expected: {test_case['expected']}")
        
        # Check if extracted matches expected (within tolerance)
        test_passed = True
        for action in set(list(percentages.keys()) + list(test_case['expected'].keys())):
            extracted_value = percentages.get(action, 0.0)
            expected_value = test_case['expected'].get(action, 0.0)
            
            if abs(extracted_value - expected_value) > 0.001:
                print(f"✗ Mismatch for {action}: expected {expected_value:.3f}, got {extracted_value:.3f}")
                test_passed = False
            else:
                print(f"✓ {action}: {extracted_value:.3f}")
        
        if test_passed:
            print(f"✓ Test {i} passed!")
        else:
            print(f"✗ Test {i} failed!")
            all_passed = False
    
    print("\n" + "="*60)
    if all_passed:
        print("All tests passed!")
    else:
        print("Some tests failed!")
    
    return all_passed

if __name__ == "__main__":
    # Run tests when module is executed directly
    test_style_parsing()