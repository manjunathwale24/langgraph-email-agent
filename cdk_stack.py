from aws_cdk import (
    App,
    Duration,
    Stack,
    aws_lambda as _lambda,
    aws_sns as sns,
    aws_stepfunctions as sfn,
    aws_stepfunctions_tasks as tasks,
)
from constructs import Construct


class EmailAgentStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # 1. SNS Topic for refund approval notifications
        approval_topic = sns.Topic(self, "RefundApprovalTopic")

        # 2. Lambda running the LangGraph workflow
        workflow_fn = _lambda.Function(
            self,
            "EmailWorkflowFn",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="langraph2.lambda_handler",
            code=_lambda.Code.from_asset("."),
            timeout=Duration.minutes(5),
            environment={
                "APPROVAL_SNS_TOPIC_ARN": approval_topic.topic_arn,
            },
        )
        approval_topic.grant_publish(workflow_fn)

        # 3. Step Functions Task pausing with waitForTaskToken
        run_workflow = tasks.LambdaInvoke(
            self,
            "RunEmailWorkflow",
            lambda_function=workflow_fn,
            integration_pattern=sfn.IntegrationPattern.WAIT_FOR_TASK_TOKEN,
            payload=sfn.TaskInput.from_object(
                {
                    "task_token": sfn.JsonPath.task_token,
                    "emails": sfn.JsonPath.object_at("$.emails"),
                }
            ),
        )

        sfn.StateMachine(
            self,
            "EmailApprovalStateMachine",
            definition_body=sfn.DefinitionBody.from_chainable(run_workflow),
            timeout=Duration.days(7),
        )


app = App()
EmailAgentStack(app, "EmailAgentStack")
app.synth()
