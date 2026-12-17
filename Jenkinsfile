

pipeline {
    agent any

    environment {
        PYTHON = 'C:\\Users\\Daniya Shaikh\\AppData\\Local\\Python\\pythoncore-3.14-64\\python.exe'
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Fetching CloudDeploy from GitHub'
                checkout scm
            }
        }

        stage('Install Flask') {
            steps {
                bat '"%PYTHON%" -m pip install Flask==3.1.3'
            }
        }

        stage('Validate Application') {
            steps {
                bat '"%PYTHON%" -m py_compile app.py'
                bat 'if not exist templates\\index.html exit 1'
                bat 'if not exist static\\style.css exit 1'
                echo 'CloudDeploy files validated successfully!'
            }
        }

        stage('Test Flask') {
            steps {
                bat '"%PYTHON%" -c "import flask; print(\'Flask is working!\')"'
            }
        }
    }

    post {
        success {
            echo 'CloudDeploy CI pipeline completed successfully!'
        }
        failure {
            echo 'Pipeline failed. Check console output.'
        }
    }
}

