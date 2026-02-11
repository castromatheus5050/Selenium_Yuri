# main.py
import sys
import time
import json
from modules.driver_manager import DriverManager
from modules.matrix_extractor import MatrixExtractor

class PokerSolverScraper:
    def __init__(self):
        """
        Initialize the PokerSolverScraper
        """
        self.driver_manager = DriverManager()
        self.matrix_extractor = MatrixExtractor()
    
    def run(self, urls, manual_login_url=None):
        """
        Main execution method
        """
        print("\n" + "="*60)
        print("POKER SOLVER SCRAPER")
        print("="*60)
        
        try:
            # Setup driver
            driver = self.driver_manager.setup_driver()
            
            # Check if we need manual login
            needs_manual_login = False
            
            if manual_login_url:
                print("\nManual login required...")
                needs_manual_login = True
            else:
                # Try auto-login with first URL
                if not self.driver_manager.auto_login(urls[0]):
                    print("\nAuto-login failed. Manual login required.")
                    needs_manual_login = True
            
            # Perform manual login if needed
            if needs_manual_login:
                if not manual_login_url:
                    print("✗ No manual login URL provided. Cannot proceed.")
                    return []
                
                if not self.driver_manager.manual_login(manual_login_url):
                    print("✗ Manual login failed. Exiting.")
                    return []
            
            # Process each URL
            all_extracted_data = []
            
            for i, url in enumerate(urls, 1):
                print(f"\n{'='*60}")
                print(f"Processing URL {i}/{len(urls)}")
                print(f"URL: {url}")
                print("="*60)
                
                # Navigate to URL (skip first if we already loaded it during login)
                if i > 1 or not needs_manual_login:
                    driver.get(url)
                    time.sleep(3)  # Wait for page to load
                    
                    # Verify authentication is still valid
                    if not self.driver_manager.wait_for_matrix_table():
                        print("✗ Authentication lost. Exiting.")
                        break
                
                # Extract matrix data
                extracted_data = self.matrix_extractor.extract_matrix_data(driver)
                all_extracted_data.extend(extracted_data)
                
                # Display sample of extracted data
                if extracted_data:
                    print(f"\nSample extracted data (first 5 hands):")
                    for j, data in enumerate(extracted_data[:5], 1):
                        print(f"\n  {j}. Hand: {data['hand']}")
                        print(f"     Fold: {data['fold_percentage']:.2%}")
                        print(f"     Call: {data['call_percentage']:.2%}")
                        print(f"     Raise: {data['raise_percentage']:.2%}")
                        total = data['fold_percentage'] + data['call_percentage'] + data['raise_percentage']
                        print(f"     Total: {total:.2%}")
            
            print(f"\n{'='*60}")
            print("EXTRACTION COMPLETE")
            print("="*60)
            print(f"Total hands extracted: {len(all_extracted_data)}")
            
            # Return the extracted data
            return all_extracted_data
            
        except Exception as e:
            print(f"\n✗ Critical error during execution: {e}")
            raise  # Stop running as required
        
        finally:
            # Keep browser open for inspection
            print("\nBrowser will remain open for inspection.")
            print("You can close it manually when done.")
    
    def close(self):
        """
        Cleanup resources
        """
        self.driver_manager.close()


def format_for_json(data_list):
    """
    Format the extracted data to match the required JSON structure
    Removes cell_id and keeps only hand and percentages
    """
    formatted_data = []
    
    for item in data_list:
        formatted_item = {
            "hand": item["hand"],
            "fold_percentage": float(item["fold_percentage"]),
            "call_percentage": float(item["call_percentage"]),
            "raise_percentage": float(item["raise_percentage"])
        }
        formatted_data.append(formatted_item)
    
    return formatted_data


def save_to_json(data, filename="extracted_hands.json"):
    """
    Save data to JSON file
    """
    try:
        with open(filename, 'w') as json_file:
            json.dump(data, json_file, indent=2)
        print(f"✓ Data saved to {filename}")
        return True
    except Exception as e:
        print(f"✗ Error saving JSON: {e}")
        return False


# Example usage
if __name__ == "__main__":
    # Test with the provided URLs
    auth_url = "https://app.gtowizard.com/solutions?solution_type=gwiz&gmfs_solution_tab=ai_sols&gametype=Cash6m50zSimple25Open_SimpleIP&depth=100&gmff_depth=100&gmff_type=simplified&gmff_rake=NL50&gmff_opening_size=25x&gmfft_sort_key=0&gmfft_sort_order=desc&preflop_actions=F-F-R2.5-F-F-R13&history_spot=6&gmff__3bet_size=gto&soltab=strategy"
    
    test_urls = [
        "https://app.gtowizard.com/solutions?solution_type=gwiz&gmfs_solution_tab=ai_sols&gametype=Cash6m50zSimple25Open_SimpleIP&depth=100&gmff_depth=100&gmff_type=simplified&gmff_rake=NL50&gmff_opening_size=25x&gmfft_sort_key=0&gmfft_sort_order=desc&preflop_actions=F-F-R2.5-F-F-R13&history_spot=6&gmff__3bet_size=gto&soltab=strategy&board=",
        "https://app.gtowizard.com/solutions?solution_type=gwiz&gmfs_solution_tab=ai_sols&gametype=Cash6m50zSimple25Open_SimpleIP&depth=100&gmff_depth=100&gmff_type=simplified&gmff_rake=NL50&gmff_opening_size=25x&gmfft_sort_key=0&gmfft_sort_order=desc&preflop_actions=F-F-R2.5-F-F-R13&history_spot=4&gmff__3bet_size=gto&soltab=strategy"
    ]
    
    scraper = PokerSolverScraper()
    
    try:
        # Run with manual login URL for first run
        # For subsequent runs, remove the manual_login_url parameter
        extracted_data = scraper.run(
            urls=test_urls,
        )
        
        # Display summary
        if extracted_data:
            print("\nExtraction Summary:")
            print(f"Total hands: {len(extracted_data)}")
            
            # Show a few examples
            print("\nFirst 5 extracted hands as example:")
            for i, data in enumerate(extracted_data[:5], 1):
                print(f"\nHand {i}:")
                print(f"  Hand: {data['hand']}")
                print(f"  Fold: {data['fold_percentage']:.2%}")
                print(f"  Call: {data['call_percentage']:.2%}")
                print(f"  Raise: {data['raise_percentage']:.2%}")
                total = data['fold_percentage'] + data['call_percentage'] + data['raise_percentage']
                print(f"  Total: {total:.2%}")
            
            # Format data for JSON and save
            formatted_data = format_for_json(extracted_data)
            
            # Save to JSON file
            if save_to_json(formatted_data, "extracted_hands.json"):
                # Display first 3 items from JSON for verification
                print("\nJSON Structure Example (first 3 hands):")
                for i, item in enumerate(formatted_data[:3], 1):
                    print(f"\n{i}. {json.dumps(item, indent=2)}")
                
                # Validate JSON structure
                print("\n✓ JSON structure validation:")
                print(f"  Type: {type(formatted_data)} (should be list)")
                print(f"  Number of items: {len(formatted_data)}")
                if formatted_data:
                    first_item = formatted_data[0]
                    print(f"  First item keys: {list(first_item.keys())}")
                    print(f"  First item types: {{'hand': {type(first_item['hand'])}, "
                          f"'fold_percentage': {type(first_item['fold_percentage'])}, "
                          f"'call_percentage': {type(first_item['call_percentage'])}, "
                          f"'raise_percentage': {type(first_item['raise_percentage'])}}}")
    
    except KeyboardInterrupt:
        print("\n\nProcess interrupted by user.")
    
    except Exception as e:
        print(f"\n✗ Fatal error: {e}")
    
    finally:
        # Note: Browser stays open as per requirement
        print("\nProgram execution complete.")
        print("Browser remains open for manual inspection.")