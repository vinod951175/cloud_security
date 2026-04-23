import json
import boto3
import os

sns = boto3.client('sns')
ssm = boto3.client('ssm')

ALERT_TOPIC_ARN = os.environ.get('ALERT_TOPIC_ARN', 'arn:aws:sns:us-east-1:123456789012:security-alerts')


def lambda_handler(event, context):
    print('Received GuardDuty event:', json.dumps(event))
    finding = event.get('detail', {}).get('service', {}).get('eventFirstSeen')
    if not finding:
        print('No GuardDuty detail found; exiting')
        return {'status': 'ignored'}

    finding_id = event['detail']['id']
    severity = event['detail']['severity']
    title = event['detail']['title']
    resource = event['detail']['resource']['resourceType']
    account_id = event['detail']['accountId']

    message = (
        f"GuardDuty finding detected: {title}\n"
        f"Severity: {severity}\n"
        f"Resource: {resource}\n"
        f"Account: {account_id}\n"
        f"Finding ID: {finding_id}\n"
    )

    sns.publish(
        TopicArn=ALERT_TOPIC_ARN,
        Subject=f"GuardDuty Alert: {title}",
        Message=message,
    )

    if 'iam:PassRole' in title.lower():
        isolate_instance(account_id, finding_id)

    return {'status': 'notified', 'finding_id': finding_id}


def isolate_instance(account_id, finding_id):
    print('Simulating incident response for', finding_id)
    # Placeholder logic for isolation workflows
    return {
        'action': 'isolate-instance',
        'account_id': account_id,
        'finding_id': finding_id,
    }
