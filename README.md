# AWS Quota Checker

> Checks AWS service quota **L-1216C47A** across multiple accounts

## Quick Setup

```bash
# 1. Navigate to quota checker
cd quota-checker

# 2. Configure credentials  
cp .env.example .env
# Edit .env with your AWS credentials

# 3. Configure accounts
cp quota_accounts.csv.example quota_accounts.csv  
# Add your account numbers (one per line)

# 4. Run quota check
python run_quota_check.py
```

## Output

Results are saved to CSV file: `quota_results_L-1216C47A_YYYYMMDD_HHMMSS.csv`

**CSV Columns:**
- `account_id` - AWS Account Number
- `status` - SUCCESS/ERROR
- `service_code` - AWS Service (e.g., ec2, vpc)
- `service_name` - Service Name
- `quota_name` - Quota Description  
- `value` - Current Quota Value
- `unit` - Quota Unit
- `adjustable` - Can be increased
- `default_value` - AWS Default Value

## Files

```
├── quota_checker.py           # Main quota checking script
├── run_quota_check.py         # Simple launcher
├── .env.example               # Credentials template
├── quota_accounts.csv.example # Account list template
└── README.md                  # This file
```

## Configuration

**`.env` file:**
```env
AWS_ACCESS_KEY_ID=AKIAXXXXXXXXXXXXXXXX
AWS_SECRET_ACCESS_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
AWS_DEFAULT_REGION=ap-south-1
CROSS_ACCOUNT_ROLE=nl-admin-dont-del
```

**`quota_accounts.csv` file:**
```
373082062070
446134620825
678653139164
```

## Quota Code L-1216C47A

This quota is typically related to AWS EC2 or VPC services. The script automatically searches across services to find the exact quota.

## Prerequisites

- Cross-account IAM role: `nl-admin-dont-del` in target accounts
- Role must have `servicequotas:GetServiceQuota` permissions
- Python with `boto3` library
