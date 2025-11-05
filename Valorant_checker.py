#!/usr/bin/env python3
import os
import requests
import json
import time
import sys
from datetime import datetime
import re

# Colors for terminal
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    RESET = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def animate_text(text, delay=0.03):
    """Animate text printing"""
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print()

def clear_screen():
    os.system('clear')

def print_banner():
    banner = f"""
{Colors.CYAN}{Colors.BOLD}
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    ██████╗ █████╗ ██╗      █████╗ ██████╗ ████████╗███████╗ ║
║   ██╔════╝██╔══██╗██║     ██╔══██╗██╔══██╗╚══██╔══╝██╔════╝ ║
║   ██║     ███████║██║     ███████║██████╔╝   ██║   █████╗   ║
║   ██║     ██╔══██║██║     ██╔══██║██╔══██╗   ██║   ██╔══╝   ║
║   ╚██████╗██║  ██║███████╗██║  ██║██║  ██║   ██║   ███████╗ ║
║    ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝   ╚══════╝ ║
║                                                              ║
║              {Colors.MAGENTA}VALORANT ACCOUNT CHECKER{Colors.CYAN}                ║
║                   {Colors.YELLOW}By Xeidzc{Colors.CYAN}                             ║
║               {Colors.GREEN}Account Security Analyzer{Colors.CYAN}                 ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
{Colors.RESET}
"""
    print(banner)

def loading_animation(text, duration=2):
    """Display loading animation"""
    print(f"{Colors.YELLOW}{text}", end='', flush=True)
    for i in range(duration * 4):
        time.sleep(0.25)
        print(f"{Colors.YELLOW}.", end='', flush=True)
    print(f"{Colors.RESET}")

def check_valorant_account(email, password):
    """
    Check Valorant account using Riot Games API
    """
    # Riot Games authentication endpoints
    auth_url = "https://auth.riotgames.com/api/v1/authorization"
    entitlements_url = "https://entitlements.auth.riotgames.com/api/token/v1"
    userinfo_url = "https://auth.riotgames.com/userinfo"
    
    # Session to maintain cookies
    session = requests.Session()
    
    # Headers for Riot Games API
    headers = {
        'User-Agent': 'RiotClient/43.0.1.4195386.4190634 rso-auth (Windows;10;;Professional, x64)',
        'Content-Type': 'application/json',
        'Accept': 'application/json',
    }
    
    try:
        # Step 1: Initialize authentication
        auth_data = {
            "client_id": "play-valorant-web-prod",
            "nonce": "1",
            "redirect_uri": "https://playvalorant.com/opt_in",
            "response_type": "token id_token",
            "scope": "account openid"
        }
        
        response = session.post(auth_url, json=auth_data, headers=headers)
        if response.status_code != 200:
            return None
        
        # Step 2: Perform authentication with credentials
        login_data = {
            "type": "auth",
            "username": email,
            "password": password,
            "remember": True
        }
        
        response = session.put(auth_url, json=login_data, headers=headers)
        
        if response.status_code == 200:
            # Extract access token from response
            response_data = response.json()
            
            if 'error' in response_data:
                return None
            
            # Parse the URI to get tokens
            if 'response' in response_data and 'parameters' in response_data['response']:
                uri = response_data['response']['parameters']['uri']
                
                # Extract access token from URI
                access_token_match = re.search(r'access_token=([^&]*)', uri)
                if access_token_match:
                    access_token = access_token_match.group(1)
                    
                    # Step 3: Get entitlements token
                    entitlements_headers = {
                        'Authorization': f'Bearer {access_token}',
                        'Content-Type': 'application/json'
                    }
                    
                    entitlements_response = session.post(entitlements_url, headers=entitlements_headers, json={})
                    
                    if entitlements_response.status_code == 200:
                        entitlements_token = entitlements_response.json().get('entitlements_token')
                        
                        # Step 4: Get user info
                        userinfo_headers = {
                            'Authorization': f'Bearer {access_token}',
                            'Content-Type': 'application/json'
                        }
                        
                        userinfo_response = session.get(userinfo_url, headers=userinfo_headers)
                        
                        if userinfo_response.status_code == 200:
                            user_info = userinfo_response.json()
                            
                            # Step 5: Get Valorant account data
                            puuid = user_info.get('sub')
                            game_name = user_info.get('acct', {}).get('game_name')
                            tag_line = user_info.get('acct', {}).get('tag_line')
                            
                            # Get player MMR and rank info
                            pd_url = f"https://pd.{'na' if not user_info.get('affinity') else user_info.get('affinity')}.a.pvp.net/mmr/v1/players/{puuid}"
                            
                            pd_headers = {
                                'Authorization': f'Bearer {access_token}',
                                'X-Riot-Entitlements-JWT': entitlements_token,
                                'Content-Type': 'application/json'
                            }
                            
                            # Get competitive data
                            competitive_url = f"https://pd.{'na' if not user_info.get('affinity') else user_info.get('affinity')}.a.pvp.net/mmr/v1/players/{puuid}/competitiveupdates?queue=competitive&startIndex=0&endIndex=1"
                            
                            competitive_response = session.get(competitive_url, headers=pd_headers)
                            
                            # Get store data
                            store_url = f"https://pd.{'na' if not user_info.get('affinity') else user_info.get('affinity')}.a.pvp.net/store/v2/storefront/{puuid}"
                            
                            store_response = session.get(store_url, headers=pd_headers)
                            
                            # Get wallet data
                            wallet_url = f"https://pd.{'na' if not user_info.get('affinity') else user_info.get('affinity')}.a.pvp.net/store/v1/wallet/{puuid}"
                            
                            wallet_response = session.get(wallet_url, headers=pd_headers)
                            
                            # Compile account data
                            account_data = {
                                'status': 'active',
                                'username': game_name or 'N/A',
                                'tagline': tag_line or 'N/A',
                                'puuid': puuid,
                                'region': user_info.get('affinity', 'N/A').upper(),
                                'account_verified': user_info.get('email_verified', False),
                                'created_at': user_info.get('acct', {}).get('created_at', 'N/A')
                            }
                            
                            # Add competitive data if available
                            if competitive_response.status_code == 200:
                                comp_data = competitive_response.json()
                                if comp_data and 'Matches' in comp_data and comp_data['Matches']:
                                    latest_match = comp_data['Matches'][0]
                                    account_data['latest_rank'] = latest_match.get('TierAfterUpdate', 0)
                                    account_data['latest_rr'] = latest_match.get('RankedRatingAfterUpdate', 0)
                            
                            # Add wallet data if available
                            if wallet_response.status_code == 200:
                                wallet_data = wallet_response.json()
                                account_data['valorant_points'] = wallet_data.get('Balances', {}).get('85ad13f7-3d1b-5128-9eb2-7cd8ee0b5741', 0)
                                account_data['radianite_points'] = wallet_data.get('Balances', {}).get('e59aa87c-4cbf-517a-5983-6e81511be9b7', 0)
                            
                            # Add store data if available
                            if store_response.status_code == 200:
                                store_data = store_response.json()
                                account_data['daily_store_available'] = bool(store_data.get('SkinsPanelLayout', {}).get('SingleItemStoreOffers', []))
                            
                            return account_data
        
        return None
        
    except Exception as e:
        print(f"{Colors.RED}Authentication error: {str(e)}{Colors.RESET}")
        return None

def check_account_by_credentials():
    """Check Valorant account by email and password"""
    clear_screen()
    print(f"{Colors.GREEN}{Colors.BOLD}[ VALORANT ACCOUNT CHECKER ]{Colors.RESET}")
    
    print(f"\n{Colors.YELLOW}Enter Account Credentials:{Colors.RESET}")
    email = input(f"{Colors.CYAN}Riot ID Email: {Colors.RESET}").strip()
    password = input(f"{Colors.CYAN}Password: {Colors.RESET}").strip()
    
    if not email or not password:
        print(f"\n{Colors.RED}Email and password cannot be empty!{Colors.RESET}")
        input("Press Enter to continue...")
        return
    
    loading_animation(f"Checking Valorant account: {email}")
    
    try:
        # Check Valorant account
        account_data = check_valorant_account(email, password)
        
        if not account_data:
            print(f"\n{Colors.RED}❌ ACCOUNT NOT FOUND OR INVALID CREDENTIALS{Colors.RESET}")
            print(f"{Colors.YELLOW}Please check your email and password.{Colors.RESET}")
            input(f"\n{Colors.YELLOW}Press Enter to continue...{Colors.RESET}")
            return
        
        print(f"\n{Colors.GREEN}✅ ACCOUNT FOUND SUCCESSFULLY{Colors.RESET}")
        print(f"{Colors.CYAN}{'='*60}{Colors.RESET}")
        
        # Display account information
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎯 ACCOUNT INFORMATION:{Colors.RESET}")
        print(f"{Colors.YELLOW}Riot ID: {Colors.WHITE}{account_data['username']}#{account_data['tagline']}{Colors.RESET}")
        print(f"{Colors.YELLOW}Email: {Colors.WHITE}{email}{Colors.RESET}")
        print(f"{Colors.YELLOW}Status: {Colors.GREEN}{account_data['status'].upper()}{Colors.RESET}")
        print(f"{Colors.YELLOW}Region: {Colors.WHITE}{account_data['region']}{Colors.RESET}")
        print(f"{Colors.YELLOW}PUUID: {Colors.WHITE}{account_data['puuid']}{Colors.RESET}")
        
        print(f"\n{Colors.GREEN}{Colors.BOLD}💰 IN-GAME CURRENCY:{Colors.RESET}")
        print(f"{Colors.YELLOW}Valorant Points: {Colors.MAGENTA}{account_data.get('valorant_points', 'N/A')} VP{Colors.RESET}")
        print(f"{Colors.YELLOW}Radianite Points: {Colors.CYAN}{account_data.get('radianite_points', 'N/A')} RP{Colors.RESET}")
        
        print(f"\n{Colors.GREEN}{Colors.BOLD}🔐 ACCOUNT SECURITY:{Colors.RESET}")
        print(f"{Colors.YELLOW}Email Verified: {Colors.GREEN if account_data.get('account_verified') else Colors.RED}{'✅ Yes' if account_data.get('account_verified') else '❌ No'}{Colors.RESET}")
        print(f"{Colors.YELLOW}Account Created: {Colors.WHITE}{account_data.get('created_at', 'N/A')}{Colors.RESET}")
        
        # Rank information if available
        if 'latest_rank' in account_data:
            rank_tiers = {
                0: "Unranked", 1: "Unused1", 2: "Unused2", 3: "Iron 1", 4: "Iron 2", 5: "Iron 3",
                6: "Bronze 1", 7: "Bronze 2", 8: "Bronze 3", 9: "Silver 1", 10: "Silver 2",
                11: "Silver 3", 12: "Gold 1", 13: "Gold 2", 14: "Gold 3", 15: "Platinum 1",
                16: "Platinum 2", 17: "Platinum 3", 18: "Diamond 1", 19: "Diamond 2",
                20: "Diamond 3", 21: "Ascendant 1", 22: "Ascendant 2", 23: "Ascendant 3",
                24: "Immortal 1", 25: "Immortal 2", 26: "Immortal 3", 27: "Radiant"
            }
            current_rank = rank_tiers.get(account_data['latest_rank'], "Unknown")
            print(f"\n{Colors.GREEN}{Colors.BOLD}🏆 COMPETITIVE RANK:{Colors.RESET}")
            print(f"{Colors.YELLOW}Current Rank: {Colors.CYAN}{current_rank}{Colors.RESET}")
            if account_data.get('latest_rr', 0) > 0:
                print(f"{Colors.YELLOW}Rank Rating: {Colors.WHITE}{account_data['latest_rr']} RR{Colors.RESET}")
        
        # Store availability
        if account_data.get('daily_store_available'):
            print(f"\n{Colors.GREEN}{Colors.BOLD}🛒 STORE STATUS:{Colors.RESET}")
            print(f"{Colors.YELLOW}Daily Store: {Colors.GREEN}Available ✅{Colors.RESET}")
        
        # Account analysis
        print(f"\n{Colors.GREEN}{Colors.BOLD}📊 ACCOUNT ANALYSIS:{Colors.RESET}")
        
        # Security analysis
        if account_data.get('account_verified'):
            print(f"{Colors.YELLOW}Security: {Colors.GREEN}Good ✅{Colors.RESET}")
        else:
            print(f"{Colors.YELLOW}Security: {Colors.YELLOW}Needs Verification ⚠️{Colors.RESET}")
        
        # Value analysis based on VP
        vp = account_data.get('valorant_points', 0)
        if vp > 5000:
            print(f"{Colors.YELLOW}Account Value: {Colors.MAGENTA}High 💎{Colors.RESET}")
        elif vp > 1000:
            print(f"{Colors.YELLOW}Account Value: {Colors.GREEN}Medium 💰{Colors.RESET}")
        else:
            print(f"{Colors.YELLOW}Account Value: {Colors.CYAN}Standard ⚔️{Colors.RESET}")
        
        # Save results option
        save_data = input(f"\n{Colors.YELLOW}Save account info to file? (y/n): {Colors.RESET}").lower()
        if save_data == 'y':
            filename = f"valorant_account_{email.split('@')[0]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, 'w') as f:
                f.write("Valorant Account Analysis Report\n")
                f.write(f"Date: {datetime.now()}\n")
                f.write(f"Email: {email}\n")
                f.write("="*50 + "\n\n")
                
                f.write("ACCOUNT INFORMATION:\n")
                f.write(f"Riot ID: {account_data['username']}#{account_data['tagline']}\n")
                f.write(f"Status: {account_data['status']}\n")
                f.write(f"Region: {account_data['region']}\n")
                f.write(f"PUUID: {account_data['puuid']}\n\n")
                
                f.write("IN-GAME CURRENCY:\n")
                f.write(f"Valorant Points: {account_data.get('valorant_points', 'N/A')}\n")
                f.write(f"Radianite Points: {account_data.get('radianite_points', 'N/A')}\n\n")
                
                f.write("ACCOUNT SECURITY:\n")
                f.write(f"Email Verified: {account_data.get('account_verified', False)}\n")
                f.write(f"Account Created: {account_data.get('created_at', 'N/A')}\n")
                
                if 'latest_rank' in account_data:
                    rank_tiers = {
                        0: "Unranked", 3: "Iron 1", 4: "Iron 2", 5: "Iron 3",
                        6: "Bronze 1", 7: "Bronze 2", 8: "Bronze 3", 9: "Silver 1", 10: "Silver 2",
                        11: "Silver 3", 12: "Gold 1", 13: "Gold 2", 14: "Gold 3", 15: "Platinum 1",
                        16: "Platinum 2", 17: "Platinum 3", 18: "Diamond 1", 19: "Diamond 2",
                        20: "Diamond 3", 21: "Ascendant 1", 22: "Ascendant 2", 23: "Ascendant 3",
                        24: "Immortal 1", 25: "Immortal 2", 26: "Immortal 3", 27: "Radiant"
                    }
                    current_rank = rank_tiers.get(account_data['latest_rank'], "Unknown")
                    f.write(f"Current Rank: {current_rank}\n")
                    f.write(f"Rank Rating: {account_data.get('latest_rr', 0)}\n")
            
            print(f"{Colors.GREEN}Account info saved to: {filename}{Colors.RESET}")
    
    except Exception as e:
        print(f"{Colors.RED}Error checking Valorant account: {str(e)}{Colors.RESET}")
    
    input(f"\n{Colors.YELLOW}Press Enter to continue...{Colors.RESET}")

def bulk_account_check():
    """Bulk check multiple Valorant accounts"""
    clear_screen()
    print(f"{Colors.GREEN}{Colors.BOLD}[ BULK VALORANT ACCOUNT CHECKER ]{Colors.RESET}")
    
    print(f"\n{Colors.CYAN}Enter accounts in format: email:password{Colors.RESET}")
    print(f"{Colors.YELLOW}One account per line (press Ctrl+D when done):{Colors.RESET}")
    
    accounts = []
    try:
        while True:
            line = input()
            if ':' in line:
                email, password = line.split(':', 1)
                accounts.append({'email': email.strip(), 'password': password.strip()})
    except EOFError:
        pass
    
    if not accounts:
        print(f"{Colors.RED}No accounts provided!{Colors.RESET}")
        input("Press Enter to continue...")
        return
    
    print(f"\n{Colors.CYAN}Checking {len(accounts)} accounts...{Colors.RESET}")
    
    results = []
    
    for account in accounts:
        email = account['email']
        password = account['password']
        
        print(f"\n{Colors.YELLOW}Checking: {email}{Colors.RESET}")
        
        try:
            account_data = check_valorant_account(email, password)
            
            if account_data:
                result = {
                    'email': email,
                    'status': 'VALID',
                    'username': account_data['username'],
                    'tagline': account_data['tagline'],
                    'region': account_data['region'],
                    'valorant_points': account_data.get('valorant_points', 0)
                }
                print(f"{Colors.GREEN}✓ Valid - {account_data['username']}#{account_data['tagline']} ({account_data['region']}){Colors.RESET}")
            else:
                result = {
                    'email': email,
                    'status': 'INVALID',
                    'username': 'N/A',
                    'tagline': 'N/A',
                    'region': 'N/A',
                    'valorant_points': 0
                }
                print(f"{Colors.RED}✗ Invalid credentials{Colors.RESET}")
            
            results.append(result)
            
        except Exception as e:
            print(f"{Colors.RED}✗ Error checking {email}{Colors.RESET}")
            result = {
                'email': email,
                'status': 'ERROR',
                'username': 'N/A',
                'tagline': 'N/A',
                'region': 'N/A',
                'valorant_points': 0
            }
            results.append(result)
        
        time.sleep(2)  # Rate limiting to avoid API abuse
    
    # Display summary
    print(f"\n{Colors.GREEN}{Colors.BOLD}BULK CHECK SUMMARY:{Colors.RESET}")
    print(f"{Colors.CYAN}{'='*50}{Colors.RESET}")
    
    valid_count = len([r for r in results if r['status'] == 'VALID'])
    invalid_count = len([r for r in results if r['status'] == 'INVALID'])
    error_count = len([r for r in results if r['status'] == 'ERROR'])
    
    print(f"{Colors.YELLOW}Total Checked: {Colors.WHITE}{len(accounts)}{Colors.RESET}")
    print(f"{Colors.YELLOW}Valid Accounts: {Colors.GREEN}{valid_count}{Colors.RESET}")
    print(f"{Colors.YELLOW}Invalid Accounts: {Colors.RED}{invalid_count}{Colors.RESET}")
    print(f"{Colors.YELLOW}Errors: {Colors.YELLOW}{error_count}{Colors.RESET}")
    
    # Save results
    save_results = input(f"\n{Colors.YELLOW}Save bulk results to file? (y/n): {Colors.RESET}").lower()
    if save_results == 'y':
        filename = f"valorant_bulk_check_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, 'w') as f:
            f.write("Valorant Bulk Account Check Results\n")
            f.write(f"Date: {datetime.now()}\n")
            f.write(f"Total Checked: {len(accounts)}\n")
            f.write(f"Valid Accounts: {valid_count}\n")
            f.write(f"Invalid Accounts: {invalid_count}\n")
            f.write("="*60 + "\n\n")
            
            for result in results:
                f.write(f"Email: {result['email']}\n")
                f.write(f"Status: {result['status']}\n")
                f.write(f"Riot ID: {result['username']}#{result['tagline']}\n")
                f.write(f"Region: {result['region']}\n")
                f.write(f"Valorant Points: {result['valorant_points']}\n")
                f.write("-" * 40 + "\n")
        
        print(f"{Colors.GREEN}Results saved to: {filename}{Colors.RESET}")
    
    input(f"\n{Colors.YELLOW}Press Enter to continue...{Colors.RESET}")

def main():
    while True:
        clear_screen()
        print_banner()
        
        print(f"{Colors.GREEN}{Colors.BOLD}[ MAIN MENU ]{Colors.RESET}")
        print(f"{Colors.CYAN}{'='*50}{Colors.RESET}")
        print(f"{Colors.GREEN}[ 1 ] Check Single Account{Colors.RESET}")
        print(f"{Colors.BLUE}[ 2 ] Bulk Account Check{Colors.RESET}")
        print(f"{Colors.RED}[ 0 ] Exit{Colors.RESET}")
        print(f"{Colors.CYAN}{'='*50}{Colors.RESET}")
        
        choice = input(f"\n{Colors.YELLOW}[ + ] Select Option : {Colors.RESET}").strip()
        
        if choice == '1':
            check_account_by_credentials()
        elif choice == '2':
            bulk_account_check()
        elif choice == '0':
            print(f"\n{Colors.CYAN}Thank you for using Valorant Account Checker!{Colors.RESET}")
            print(f"{Colors.YELLOW}Created by Xeidzc{Colors.RESET}")
            break
        else:
            print(f"{Colors.RED}Invalid option! Please try again.{Colors.RESET}")
            input("Press Enter to continue...")

if __name__ == "__main__":
    # Check if required packages are installed
    try:
        import requests
    except ImportError as e:
        print(f"{Colors.RED}Missing required packages. Installing...{Colors.RESET}")
        os.system('pip install requests')
        print(f"{Colors.GREEN}Packages installed. Please run the script again.{Colors.RESET}")
        exit()
    
    # Check internet connection
    try:
        requests.get('https://www.google.com', timeout=5)
    except:
        print(f"{Colors.RED}No internet connection! Account checking requires internet.{Colors.RESET}")
        input("Press Enter to continue...")
    
    main()