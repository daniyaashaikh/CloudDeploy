
pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                echo 'CloudDeploy CI/CD Pipeline Started'
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                echo 'Building CloudDeploy Docker image'
                bat 'docker build -t clouddeploy-jenkins .'
            }
        }

        stage('Test Application') {
            steps {
                echo 'Testing CloudDeploy application'
                bat 'docker run -d --name clouddeploy-test -p 5050:5000 clouddeploy-jenkins'
                bat 'timeout /t 5'
                bat 'powershell -Command "try { (Invoke-WebRequest http://localhost:5050 -UseBasicParsing).StatusCode } catch { exit 1 }"'
                bat 'docker stop clouddeploy-test'
                bat 'docker rm clouddeploy-test'
            }
        }
    }

    post {
        success {
            echo 'CloudDeploy build and test completed successfully!'
        }
        failure {
            echo 'CloudDeploy pipeline failed. Check the console output.'
        }
    }
}
