
pipeline {
    agent any

    environment {
        PYTHON = 'C:\\Users\\harsha.p.nataraj\\AppData\\Local\\Programs\\Python\\Python315\\python.exe'
        SMARTBANK_DB_PASSWORD = credentials('smartbank-db-password')
    }

    options {
        skipDefaultCheckout(true)
        timestamps()
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out SmartBank Assist from GitHub'
                checkout scm
            }
        }

        stage('Python Environment') {
            steps {
                echo 'Creating Python virtual environment'
                bat '"%PYTHON%" -m venv .venv-ci'
            }
        }

        stage('Install Dependencies') {
            steps {
                echo 'Installing project dependencies'
                bat '.venv-ci\\Scripts\\python.exe -m pip install --upgrade pip'
                bat '.venv-ci\\Scripts\\python.exe -m pip install -r requirements.txt'
            }
        }

        stage('Run Tests') {
            steps {
                echo 'Running SmartBank Assist automated tests'
                bat 'if not exist reports mkdir reports'
                bat '.venv-ci\\Scripts\\python.exe -m pytest -v --junitxml=reports\\junit.xml'
            }
        }
    }

    post {
        always {
            junit testResults: 'reports/junit.xml', allowEmptyResults: true
        }

        success {
            echo 'SmartBank Assist CI pipeline completed successfully!'
        }

        failure {
            echo 'SmartBank Assist CI pipeline failed. Check the console output.'
        }
    }
}
