import json
import boto3

ssm = boto3.client('ssm')
cloudwatch = boto3.client('cloudwatch')


def analyze_privilege_escalation(event):
    finding_id = event['detail']['id']
    title = event['detail']['title']
    if 'iam:PassRole' in title:
        return {
            'finding_id': finding_id,
            'risk': 'high',
            'recommendation': 'Review IAM role trust and rotation policies, isolate the invoking workload.'
        }
    return {
        'finding_id': finding_id,
        'risk': 'medium',
        'recommendation': 'Validate user action and audit scope.'
    }


def lambda_handler(event, context):
    result = analyze_privilege_escalation(event)
    cloudwatch.put_metric_data(
        Namespace='CloudSecurityMonitoring',
        MetricData=[
            {
                'MetricName': 'InvestigationsTriggered',
                'Value': 1,
                'Dimensions': [
                    {'Name': 'ResponseType', 'Value': 'IAMPrivilegeEscalation'}
                ]
            }
        ]
    )
    print('Incident workflow result:', result)
    return result
