#!/usr/bin/env python3
"""
Fast AWS Service Quota Checker for L-1216C47A
Optimized for speed - only essential features
"""

import boto3
import csv
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import time


def load_env():
    """Load .env file"""
    env_vars = {}
    with open(".env", "r") as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                key, value = line.strip().split("=", 1)
                env_vars[key] = value
    return env_vars


def load_accounts():
    """Load accounts from CSV"""
    accounts = []
    csv_file = "quota_accounts.csv" if os.path.exists("quota_accounts.csv") else "accounts.csv"
    with open(csv_file, "r") as f:
        for line in f:
            account = line.strip()
            if account and not account.startswith("#"):
                accounts.append(account)
    return accounts


def assume_role(session, account_id, role_name):
    """Assume cross-account role"""
    sts = session.client('sts')
    role_arn = f"arn:aws:iam::{account_id}:role/{role_name}"
    
    response = sts.assume_role(
        RoleArn=role_arn,
        RoleSessionName="QuotaChecker"
    )
    
    creds = response['Credentials']
    return boto3.Session(
        aws_access_key_id=creds['AccessKeyId'],
        aws_secret_access_key=creds['SecretAccessKey'],
        aws_session_token=creds['SessionToken'],
        region_name=session.region_name
    )


def get_quota_value(session, quota_code):
    """Get quota value - optimized for speed"""
    try:
        quotas_client = session.client('service-quotas')
        
        # Try EC2 first (most likely for L-1216C47A)
        try:
            response = quotas_client.get_service_quota(
                ServiceCode='ec2',
                QuotaCode=quota_code
            )
            return response['Quota']['Value']
        except:
            pass
        
        # Try VPC if not in EC2
        try:
            response = quotas_client.get_service_quota(
                ServiceCode='vpc',
                QuotaCode=quota_code
            )
            return response['Quota']['Value']
        except:
            pass
            
        return 'NOT_FOUND'
        
    except Exception as e:
        return 'ERROR'


def process_account(session, account_id, role_name, quota_code):
    """Process single account - thread-safe version"""
    try:
        target_session = assume_role(session, account_id, role_name)
        value = get_quota_value(target_session, quota_code)
        return {'account_id': account_id, 'value': value}
    except Exception as e:
        return {'account_id': account_id, 'value': 'ERROR'}


def save_to_csv(results, quota_code):
    """Save to simple CSV"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"quota_results_{quota_code}_{timestamp}.csv"
    
    with open(filename, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Account ID', 'Value'])
        
        for result in results:
            writer.writerow([result['account_id'], result['value']])
    
    return filename


def main():
    """Main function - optimized with parallel processing"""
    print("� Fast AWS Quota Checker (L-1216C47A) - Parallel Processing")
    print("=" * 60)
    
    quota_code = "L-1216C47A"
    
    # Load config
    env_vars = load_env()
    accounts = load_accounts()
    
    # Create session
    session = boto3.Session(
        aws_access_key_id=env_vars['AWS_ACCESS_KEY_ID'],
        aws_secret_access_key=env_vars['AWS_SECRET_ACCESS_KEY'],
        region_name=env_vars.get('AWS_DEFAULT_REGION', 'ap-south-1')
    )
    
    role_name = env_vars.get('CROSS_ACCOUNT_ROLE', 'nl-admin-dont-del')
    
    print(f"📊 Processing {len(accounts)} accounts in parallel...")
    print(f"🔧 Using quota code: {quota_code}")
    print(f"🎯 Target role: {role_name}")
    print("-" * 60)
    
    # Start timing
    start_time = time.time()
    
    # Process accounts in parallel
    results = []
    completed_count = 0
    
    # Use ThreadPoolExecutor for parallel processing
    max_workers = min(10, len(accounts))  # Limit to 10 concurrent threads
    print(f"🚀 Starting parallel processing with {max_workers} workers...")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_account = {
            executor.submit(process_account, session, account_id, role_name, quota_code): account_id 
            for account_id in accounts
        }
        
        # Process completed tasks as they finish
        for future in as_completed(future_to_account):
            account_id = future_to_account[future]
            completed_count += 1
            
            try:
                result = future.result()
                results.append(result)
                print(f"✅ [{completed_count}/{len(accounts)}] {account_id}: {result['value']}")
            except Exception as exc:
                error_result = {'account_id': account_id, 'value': 'ERROR'}
                results.append(error_result)
                print(f"❌ [{completed_count}/{len(accounts)}] {account_id}: ERROR - {str(exc)[:50]}...")
    
    # Save results
    end_time = time.time()
    processing_time = end_time - start_time
    
    print("-" * 60)
    csv_filename = save_to_csv(results, quota_code)
    
    # Summary
    success_count = sum(1 for r in results if r['value'] not in ['ERROR', 'NOT_FOUND'])
    error_count = sum(1 for r in results if r['value'] == 'ERROR')
    not_found_count = sum(1 for r in results if r['value'] == 'NOT_FOUND')
    
    print(f"\n🎉 Parallel processing completed in {processing_time:.2f} seconds!")
    print(f"⚡ Average time per account: {processing_time/len(accounts):.2f} seconds")
    print(f"📁 Results saved to: {csv_filename}")
    print(f"\n📈 Summary:")
    print(f"  ✅ Successful: {success_count}")
    print(f"  ❌ Errors: {error_count}")
    print(f"  ❓ Not Found: {not_found_count}")
    print(f"  📊 Total: {len(results)}")
    
    print(f"\n📋 Detailed Results:")
    for result in results:
        status = "✅" if result['value'] not in ['ERROR', 'NOT_FOUND'] else "❌" if result['value'] == 'ERROR' else "❓"
        print(f"  {status} {result['account_id']}: {result['value']}")


if __name__ == "__main__":
    main()
