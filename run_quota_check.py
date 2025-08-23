#!/usr/bin/env python3
"""
Simple launcher for AWS Quota Checker
"""

import os
import sys


def main():
    """Main launcher"""
    print("🔍 AWS Service Quota Checker")
    print("Checking quota: L-1216C47A")
    print("=" * 35)
    
    # Check for required files
    required_files = [".env", "quota_accounts.csv"]
    missing_files = []
    
    for file in required_files:
        if not os.path.exists(file):
            if file == ".env":
                print("❌ Missing .env file")
                print("   Copy .env.example to .env and add your AWS credentials")
                missing_files.append(file)
            elif file == "quota_accounts.csv":
                print("❌ Missing quota_accounts.csv file")
                print("   Copy quota_accounts.csv.example to quota_accounts.csv")
                print("   Add your AWS account numbers (one per line)")
                missing_files.append(file)
    
    if missing_files:
        print(f"\n📋 Create these files first:")
        for file in missing_files:
            if file == ".env":
                print(f"   cp .env.example .env")
            elif file == "quota_accounts.csv":
                print(f"   cp quota_accounts.csv.example quota_accounts.csv")
        return
    
    # Count accounts
    account_count = 0
    with open("quota_accounts.csv", "r") as f:
        for line in f:
            if line.strip() and not line.startswith("#"):
                account_count += 1
    
    print(f"✅ Found .env file")
    print(f"✅ Found quota_accounts.csv with {account_count} accounts")
    
    confirm = input(f"\nCheck quota L-1216C47A across {account_count} accounts? (y/n): ")
    if confirm.lower() != 'y':
        print("👋 Quota check cancelled")
        return
    
    # Run quota checker
    print(f"\n🚀 Starting quota check...")
    os.system("python quota_checker.py")


if __name__ == "__main__":
    main()
