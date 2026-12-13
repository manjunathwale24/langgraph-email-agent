pipeline {
    agent any

    environment {
        AWS_DEFAULT_REGION = 'ap-southeast-2'
        PYTHON = '.venv/bin/python'
    }

    stages {
        stage('Checkout & Setup') {
            steps {
                checkout scm
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt || true
                '''
            }
        }

        stage('FEA & Fault-Injection Tests') {
            steps {
                sh "${PYTHON} -m unittest test_fea.py -v"
            }
        }

        stage('LLM-as-a-Judge Evals') {
            when {
                expression { env.NVIDIA_API_KEY != null || env.OPENAI_API_KEY != null }
            }
            steps {
                sh "${PYTHON} evals.py"
            }
        }

        stage('Deploy to AWS AgentCore') {
            steps {
                sh ".venv/bin/agentcore launch"
            }
        }

        stage('Smoke Test & Observability') {
            steps {
                sh '''
                    .venv/bin/agentcore invoke '{"emails": []}'
                    aws cloudwatch put-metric-data \
                        --namespace "EmailMultiAgent" \
                        --metric-name "Deployments" \
                        --value 1 \
                        --unit "Count" \
                        --region ${AWS_DEFAULT_REGION}
                '''
                echo "CloudWatch Dashboard: https://console.aws.amazon.com/cloudwatch/home?region=${AWS_DEFAULT_REGION}#gen-ai-observability/agent-core"
            }
        }
    }

    post {
        failure {
            sh '''
                aws cloudwatch put-metric-data \
                    --namespace "EmailMultiAgent" \
                    --metric-name "DeploymentFailures" \
                    --value 1 \
                    --unit "Count" \
                    --region ${AWS_DEFAULT_REGION} || true
            '''
        }
    }
}
