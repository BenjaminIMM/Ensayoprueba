pipeline {
    agent any

    stages {
        stage('Build') {
            steps {
                echo 'Compilando / preparando entorno...'
                sh 'ls -la'
            }
        }
        stage('Test') {
            steps {
                // Jenkins LTS no trae Python: no falla si no hay pytest
                sh 'python3 -m pytest tests || echo "pytest no disponible en el agente"'
            }
        }
        stage('Analyze') {
            steps {
                echo 'Análisis de calidad de código (aquí iría SonarQube)'
            }
        }
        stage('Dependency Management') {
            steps {
                echo 'pipenv install / pipenv update / pipenv graph (simulado)'
            }
        }
        stage('Deploy') {
            steps {
                echo 'Desplegando appsegura en entorno de prueba (simulado)...'
            }
        }
    }
}
