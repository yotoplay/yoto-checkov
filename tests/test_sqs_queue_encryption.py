import pytest
from checkov.common.models.enums import CheckResult
from serverless.sqs_queue_encryption import SQSQueueEncryption

@pytest.fixture
def checker():
    return SQSQueueEncryption()

def queue(**properties):
    return {'Type': 'AWS::SQS::Queue', 'Properties': {'QueueName': 'q', **properties}}

def test_sse_sqs_only_passes(checker):
    assert checker.scan_resource_conf(queue(SqsManagedSseEnabled=True)) == CheckResult.PASSED

def test_sse_sqs_as_string_passes(checker):
    assert checker.scan_resource_conf(queue(SqsManagedSseEnabled='true')) == CheckResult.PASSED

def test_kms_only_passes(checker):
    assert checker.scan_resource_conf(queue(KmsMasterKeyId='alias/aws/sqs')) == CheckResult.PASSED

def test_kms_key_reference_passes(checker):
    conf = queue(KmsMasterKeyId={'Fn::GetAtt': ['Key', 'Arn']})
    assert checker.scan_resource_conf(conf) == CheckResult.PASSED

def test_no_encryption_fails(checker):
    assert checker.scan_resource_conf(queue()) == CheckResult.FAILED
    assert checker.failure_reason == "Properties.SqsManagedSseEnabled should be true or Properties.KmsMasterKeyId should be set"

def test_sse_sqs_false_fails(checker):
    assert checker.scan_resource_conf(queue(SqsManagedSseEnabled=False)) == CheckResult.FAILED

def test_sse_sqs_false_string_fails(checker):
    assert checker.scan_resource_conf(queue(SqsManagedSseEnabled='false')) == CheckResult.FAILED

def test_sse_sqs_false_with_kms_passes(checker):
    conf = queue(SqsManagedSseEnabled=False, KmsMasterKeyId='alias/aws/sqs')
    assert checker.scan_resource_conf(conf) == CheckResult.PASSED

def test_empty_kms_key_fails(checker):
    assert checker.scan_resource_conf(queue(KmsMasterKeyId='')) == CheckResult.FAILED

def test_missing_properties_fails(checker):
    assert checker.scan_resource_conf({'Type': 'AWS::SQS::Queue'}) == CheckResult.FAILED
