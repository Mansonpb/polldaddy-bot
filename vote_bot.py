import time
import random
from playwright.sync_api import sync_playwright

URL = "https://poll.fm/12345678"  # REPLACE WITH YOUR POLL ID

def run_votes(num_votes, candidates):
    with sync_playwright() as p:
        # Launching browser. Headless=True runs it entirely in the background without needing a visible window.
        browser = p.chromium.launch(headless=True)
        
        for i in range(1, num_votes + 1):
            print(f"--- Attempting Vote {i} of {num_votes} ---")
            context = browser.new_context()
            page = context.new_page()
            
            try:
                # Go directly to the poll. No iframes or ads!
                page.goto(URL, wait_until="domcontentloaded", timeout=60000)
                
                # We can now just scan the main page directly
                target_frame = page
                
                print("Found poll layout. Selecting candidates...")
                # Wait briefly just to let the DOM settle
                time.sleep(1)
                
                # Loop through and click each candidate's checkbox
                for candidate in candidates:
                    print(f"  -> Selecting '{candidate}'...")
                    label_locator = target_frame.locator(f"text='{candidate}'").first
                    try:
                        label_locator.click(timeout=5000)
                    except Exception as click_err:
                        print(f"  -> Click failed for '{candidate}' (maybe name is misspelled?): {click_err}")
                    
                    # Short delay between clicks
                    time.sleep(0.5)
                
                # Short delay after clicking all candidates
                time.sleep(1)
                
                # Find and click the vote button
                print("Clicking 'Vote'...")
                try:
                    # Start intercepting network traffic looking for the poll database
                    with page.expect_response(lambda r: "poll.fm" in r.url or "polldaddy.com" in r.url, timeout=15000) as response_info:
                        try:
                            # Try standard button
                            target_frame.locator("button", has_text="Vote").first.click(timeout=5000)
                        except:
                            try:
                                # Try anything with text Vote
                                target_frame.locator("text='Vote'").last.click(timeout=5000)
                            except:
                                # Try submit input
                                target_frame.locator("input[type='submit']").first.click(timeout=5000)
                    
                    # Once the response fires, capture the HTTP status code
                    network_response = response_info.value
                    
                    if network_response.status == 200:
                        print(f"[STATUS 200] Successfully placed vote {i}! (Server confirmed)")
                    elif network_response.status == 302:
                        location = network_response.headers.get("location", "")
                        if "msg=voted" in location:
                            print(f"[STATUS 302] Successfully placed vote {i}! (Confirmed via success redirect)")
                        else:
                            print(f"[WARNING: STATUS 302] Vote {i} failed! Redirect location: {location}")
                            print("--- Rate Limit Hit! Triggering a 60-second cooldown ---")
                            time.sleep(60)
                    else:
                        print(f"[WARNING: STATUS {network_response.status}] Vote {i} might have been rejected/shadowbanned!")
                        print("--- Rate Limit Hit! Triggering a 60-second cooldown ---")
                        time.sleep(60)
                        
                except Exception as net_err:
                    print(f"Timeout hitting click or waiting for network confirmation: {net_err}")
                    
            except Exception as e:
                print(f"An error occurred on vote {i}: {e}")
                
            finally:
                context.close()
                delay = random.uniform(2.0, 5.0)
                print(f"Waiting for {delay:.2f} seconds before next vote...\n")
                time.sleep(delay)
                
        browser.close()

if __name__ == "__main__":
    print("=== Multi-Candidate Poll Voting Bot ===")
    
    try:
        num_players_input = input("How many people do you want to vote for? (1-6): ")
        num_players = int(num_players_input)
        
        if num_players < 1 or num_players > 6:
            print("Please enter a number between 1 and 6.")
            exit()
            
        print("\nWARNING: Player names must be typed EXACTLY as they appear on the poll.")
        print("This is completely case-sensitive and space-sensitive (e.g., 'First Last').\n")
        
        candidates = []
        for p in range(1, num_players + 1):
            name = input(f"Enter the exact name for Player {p}: ").strip()
            candidates.append(name)
            
        print("\nNames locked in:", candidates)
        
        user_input = input("\nHow many total votes would you like to place? ")
        target_votes = int(user_input)
        if target_votes <= 0:
            print("Please enter a number greater than 0.")
        else:
            run_votes(target_votes, candidates)
            
    except ValueError:
        print("Invalid input. Please enter a valid number.")
