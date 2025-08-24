# AWS Quota Checker - Fast Parallel Processing

🚀 **High-speed AWS Service Quota Checker for L-1216C47A (EC2 On-Demand instances)**

## Features

✅ **Parallel Processing** - Uses ThreadPoolExecutor for concurrent account checking  
✅ **Optimized Performance** - Average 0.5-1 second per account  
✅ **Simple CSV Output** - Account ID and Value columns only  
✅ **Cross-Account Support** - Uses `nl-admin-dont-del` role  
✅ **Minimal Dependencies** - Only boto3 required  

## Quick Start

1. **Configure credentials:**
   ```bash
   cp .env.example .env
   # Edit .env with your AWS credentials
   ```

2. **Add account list:**
   ```bash
   cp quota_accounts.csv.example quota_accounts.csv
   # Add your AWS account IDs (one per line)
   ```

3. **Run the checker:**
   ```bash
   python quota_checker.py
   ```

## Configuration

### Environment Variables (.env)
```properties
AWS_ACCESS_KEY_ID=your_access_key_id
AWS_SECRET_ACCESS_KEY=your_secret_access_key
AWS_DEFAULT_REGION=ap-south-1
CROSS_ACCOUNT_ROLE=nl-admin-dont-del
```

### Account List (quota_accounts.csv)
```csv
788578393854
123456789012
555666777888
```

## Output

The tool generates timestamped CSV files:
- **Format**: `quota_results_L-1216C47A_YYYYMMDD_HHMMSS.csv`
- **Columns**: Account ID, Value
- **Example**: `quota_results_L-1216C47A_20250824_053406.csv`

## Performance

- **Processing**: 10 accounts in ~5-10 seconds
- **Concurrency**: Up to 10 parallel workers
- **Efficiency**: ~0.5-1 second per account (vs 3-5 seconds sequential)

## Requirements

- Python 3.7+
- boto3
- AWS credentials with STS assume role permissions
- Target accounts must have `nl-admin-dont-del` role configured

## Architecture

```
Main Script (quota_checker.py)
├── ThreadPoolExecutor (max 10 workers)
├── Cross-account role assumption (nl-admin-dont-del)
├── Service Quotas API calls (EC2/VPC services)
└── CSV output generation
```

## Quota Code L-1216C47A

This quota represents **"Running On-Demand Standard (A, C, D, H, I, M, R, T, Z) instances"** in EC2 service.

## Error Handling

- **ERROR**: Account access or API issues
- **NOT_FOUND**: Quota not found in EC2/VPC services
- **Numeric Value**: Successful quota retrieval

## Repository

- **GitHub**: [aws-quota-checker](https://github.com/harshahk003/aws-quota-checker)
- **License**: MIT
- **Version**: 2.0 (Parallel Processing)
