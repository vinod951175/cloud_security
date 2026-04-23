import json
import os
import gzip
import boto3
from botocore.exceptions import ClientError

s3 = boto3.client('s3')

DOWNLOAD_DIR = "downloaded_logs"


def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def list_bucket_objects(bucket_name, prefix=None):
    paginator = s3.get_paginator('list_objects_v2')
    params = {'Bucket': bucket_name}
    if prefix:
        params['Prefix'] = prefix

    for page in paginator.paginate(**params):
        for obj in page.get('Contents', []):
            yield obj['Key']


def download_object(bucket_name, key, target_dir):
    ensure_dir(target_dir)
    target_path = os.path.join(target_dir, os.path.basename(key))
    try:
        s3.download_file(bucket_name, key, target_path)
        return target_path
    except ClientError as e:
        print(f"Failed to download {key} from {bucket_name}: {e}")
        return None


def read_s3_log_file(file_path):
    if file_path.endswith('.gz'):
        with gzip.open(file_path, 'rt', encoding='utf-8') as f:
            return f.read()
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def parse_cloudtrail_log(content):
    data = json.loads(content)
    for record in data.get('Records', []):
        print('CloudTrail event:', record.get('eventName'), 'user:', record.get('userIdentity', {}).get('arn'))


def parse_guardduty_log(content):
    data = json.loads(content)
    for finding in data.get('detail', {}).get('findings', []) if 'detail' in data else [data]:
        print('GuardDuty finding:', finding.get('title'), 'severity:', finding.get('severity'))


def parse_cloudwatch_log_events(content):
    data = json.loads(content)
    for event in data.get('logEvents', []):
        print('CloudWatch log event:', event.get('message')[:120])


def collect_logs(bucket_name, prefix, parser_name):
    print(f"Collecting logs from bucket={bucket_name} prefix={prefix} parser={parser_name}")
    target_dir = os.path.join(DOWNLOAD_DIR, bucket_name.replace('/', '_'))
    for key in list_bucket_objects(bucket_name, prefix):
        print('  Found object:', key)
        path = download_object(bucket_name, key, target_dir)
        if not path:
            continue
        content = read_s3_log_file(path)
        if parser_name == 'cloudtrail':
            parse_cloudtrail_log(content)
        elif parser_name == 'guardduty':
            parse_guardduty_log(content)
        elif parser_name == 'cloudwatch':
            parse_cloudwatch_log_events(content)
        else:
            print(f"Unsupported parser '{parser_name}' for {key}; skipping.")


def main():
    # Replace these bucket names with your actual S3 log bucket names.
    buckets = {
        'cloudtrail': 'your-cloudtrail-log-bucket',
        'guardduty': 'your-guardduty-findings-bucket',
        'cloudwatch': 'your-cloudwatch-logs-bucket',
    }

    # Example prefixes used in AWS logging buckets.
    prefixes = {
        'cloudtrail': 'AWSLogs/',
        'guardduty': 'findings/',
        'cloudwatch': 'AWSLogs/',
    }

    collect_logs(buckets['cloudtrail'], prefixes['cloudtrail'], 'cloudtrail')
    collect_logs(buckets['guardduty'], prefixes['guardduty'], 'guardduty')
    collect_logs(buckets['cloudwatch'], prefixes['cloudwatch'], 'cloudwatch')


if __name__ == '__main__':
    main()
