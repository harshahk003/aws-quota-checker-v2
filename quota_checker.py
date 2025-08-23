#!/usr/bin/env python3
"""
Fast AWS Service Quota Checker for L-1216C47A
Optimized for speed - only essential features
"""

import boto3
import csv
import os
from datetime import datetime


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
    """Process single account - fast version"""
    print(f"Processing: {account_id}...")
    
    try:
        target_session = assume_role(session, account_id, role_name)
        value = get_quota_value(target_session, quota_code)
        print(f"  Result: {value}")
        return {'account_id': account_id, 'value': value}
    except Exception as e:
        print(f"  Error: {str(e)[:50]}...")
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
    """Main function - optimized"""
    print("🔍 Fast AWS Quota Checker (L-1216C47A)")
    print("=" * 40)
    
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
    
    print(f"Processing {len(accounts)} accounts...")
    
    # Process accounts
    results = []
    for account_id in accounts:
        result = process_account(session, account_id, role_name, quota_code)
        results.append(result)
    
    # Save results
    csv_filename = save_to_csv(results, quota_code)
    
    print(f"\n✅ Done! Results saved to: {csv_filename}")
    print(f"\nResults:")
    for result in results:
        print(f"  {result['account_id']}: {result['value']}")


if __name__ == "__main__":
    main()
