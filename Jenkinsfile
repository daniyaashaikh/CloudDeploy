
pipeline {
    agent any

    parameters {
        string(name: 'GITHUB_URL', defaultValue: '', description: 'Public GitHub repository URL')
        string(name: 'PROJECT_NAME', defaultValue: 'my-project', description: 'Project name')
        string(name: 'APP_PORT', defaultValue: '5000', description: 'Application port inside Docker')
    }

    stages {
        stage('Validate Inputs') {
            steps {
                script {
                    if (!(params.GITHUB_URL ==~ /https:\/\/github\.com\/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+(\.git)?\/?/)) {
                        error('Enter a valid public GitHub repository URL.')
                    }

                    if (!(params.PROJECT_NAME ==~ /[A-Za-z0-9-]+/)) {
                        error('Project name can contain only letters, numbers and hyphens.')
                    }

                    if (!(params.APP_PORT ==~ /[0-9]{1,5}/) ||
                        params.APP_PORT.toInteger() < 1 ||
                        params.APP_PORT.toInteger() > 65535) {
                        error('Enter a valid application port.')
                    }
                }
            }
        }

        stage('Deploy to AWS') {
            steps {
                withCredentials([file(credentialsId: 'aws-server-key', variable: 'SSH_KEY')]) {
                    powershell '''
                        $repo = $env:GITHUB_URL
                        $app = $env:PROJECT_NAME.ToLower()
                        $appPort = $env:APP_PORT
                        $buildId = $env:BUILD_NUMBER

                        # Fix SSH private key permissions
                        $currentUser = (whoami).Trim()
                        & icacls "$env:SSH_KEY" /inheritance:r
                        & icacls "$env:SSH_KEY" /grant:r "${currentUser}:(R)"

                        if ($LASTEXITCODE -ne 0) {
                            throw "Could not set SSH key permissions."
                        }

                        $remoteScript = @'
set -e

REPO="$1"
APP="$2"
APP_PORT="$3"
BUILD_ID="$4"
WORKDIR="/tmp/clouddeploy-$APP-$BUILD_ID"
IMAGE="${APP}:${BUILD_ID}"

sudo docker rm -f "$APP" 2>/dev/null || true
rm -rf "$WORKDIR"

git clone --depth 1 "$REPO" "$WORKDIR"

if [ ! -f "$WORKDIR/Dockerfile" ]; then
    echo "ERROR: Repository must contain a Dockerfile."
    exit 1
fi

cd "$WORKDIR"
sudo docker build -t "$IMAGE" .

sudo docker run -d \
    --name "$APP" \
    --restart unless-stopped \
    -p "8001:$APP_PORT" \
    "$IMAGE"

echo "DEPLOYMENT_SUCCESS"
'@

                        $remoteScript | ssh -i "$env:SSH_KEY" -o StrictHostKeyChecking=no ubuntu@15.135.239.5 "bash -s -- '$repo' '$app' '$appPort' '$buildId'"

                        if ($LASTEXITCODE -ne 0) {
                            throw "AWS deployment failed."
                        }

                        Write-Host "Application URL: http://15.135.239.5:8001"
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'Application deployed successfully to AWS!'
        }
        failure {
            echo 'Deployment failed. Check the console output.'
        }
    }
}
