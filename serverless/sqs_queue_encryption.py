from checkov.common.models.enums import CheckResult, CheckCategories
from checkov.cloudformation.checks.resource.base_resource_check import BaseResourceCheck

class SQSQueueEncryption(BaseResourceCheck):
    """Replacement for the built-in CKV_AWS_27, whose CloudFormation implementation only
    accepts KmsMasterKeyId (SSE-KMS) and so flags queues using SQS-managed SSE (SSE-SQS).
    Consumers should add CKV_AWS_27 to `skip-check` to avoid duplicate findings."""

    def __init__(self):
        name = "Ensure all data stored in the SQS queue is encrypted (SSE-SQS or SSE-KMS)"
        id = "CKV_CUSTOM_SQS_QUEUE_ENCRYPTION"
        supported_resources = ['AWS::SQS::Queue']
        categories = [CheckCategories.ENCRYPTION]
        super().__init__(name=name, id=id, categories=categories, supported_resources=supported_resources)

    def _is_true(self, value):
        # serverless/YAML may surface booleans as strings
        return value is True or (isinstance(value, str) and value.lower() == 'true')

    def scan_resource_conf(self, conf):
        properties = conf.get('Properties') or {}

        if self._is_true(properties.get('SqsManagedSseEnabled')):
            return CheckResult.PASSED

        if properties.get('KmsMasterKeyId'):
            return CheckResult.PASSED

        self.failure_reason = "Properties.SqsManagedSseEnabled should be true or Properties.KmsMasterKeyId should be set"
        return CheckResult.FAILED

    def get_evaluated_keys(self):
        return ['Properties/SqsManagedSseEnabled', 'Properties/KmsMasterKeyId']

check = SQSQueueEncryption()
