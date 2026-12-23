// Runs on a Windows Jenkins agent that uses Docker Desktop.
// DOCKER_BIN (folder of docker.exe) is a global environment variable set in Jenkins.
pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
    }

    triggers {
        githubPush()
    }

    environment {
        PATH           = "${env.DOCKER_BIN};${env.PATH}"
        // Private Docker config per workspace: finds the Compose plugin, holds the
        // Docker Hub login only during the build, and is deleted afterwards.
        DOCKER_CONFIG  = "${env.WORKSPACE}\\.docker-ci"
        IMAGE_TAG      = "${env.GIT_COMMIT}"
        IMAGE          = "assignment-portal:${env.GIT_COMMIT}"
        HUB_IMAGE      = "muhammadazan3/assignment-portal:${env.GIT_COMMIT}"
        DOCKER_TEST    = "portal-test-docker-${env.BUILD_NUMBER}"
        COMPOSE_TEST   = "portal-test-compose-${env.BUILD_NUMBER}"
    }

    stages {
        stage('Docker Info') {
            steps {
                script {
                    def plugins = "${env.DOCKER_BIN}\\..\\cli-plugins".replace('\\', '/')
                    writeFile file: '.docker-ci/config.json',
                              text: "{\"cliPluginsExtraDirs\": [\"${plugins}\"]}"
                }
                bat 'docker version'
                bat 'docker compose version'
            }
        }

        stage('Build') {
            steps {
                bat 'docker build -t %IMAGE% .'
            }
        }

        stage('Test with Docker') {
            steps {
                bat '''
                    @if not exist results mkdir results
                    docker run --name %DOCKER_TEST% --network none %IMAGE% pytest -v -p no:cacheprovider --junitxml=/results/junit.xml tests
                    @set RC=%ERRORLEVEL%
                    docker cp %DOCKER_TEST%:/results/junit.xml results\\docker.xml
                    @exit /b %RC%
                '''
            }
            post { always { junit testResults: 'results/docker.xml', allowEmptyResults: true } }
        }

        stage('Test with Compose') {
            steps {
                // A separate project name keeps this away from the running portal.
                bat '''
                    @if not exist results mkdir results
                    docker compose -p portal-ci run --name %COMPOSE_TEST% tests
                    @set RC=%ERRORLEVEL%
                    docker cp %COMPOSE_TEST%:/results/junit.xml results\\compose.xml
                    @exit /b %RC%
                '''
            }
            post { always { junit testResults: 'results/compose.xml', allowEmptyResults: true } }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub',
                                                  usernameVariable: 'HUB_USER',
                                                  passwordVariable: 'HUB_TOKEN')]) {
                    powershell '''
                        $ErrorActionPreference = 'Stop'
                        $env:HUB_TOKEN | docker login --username $env:HUB_USER --password-stdin
                        if ($LASTEXITCODE) { exit $LASTEXITCODE }
                    '''
                }
                bat 'docker tag %IMAGE% %HUB_IMAGE%'
                bat 'docker push %HUB_IMAGE%'
            }
            post { always { bat 'docker logout' } }
        }

        stage('Deploy') {
            steps {
                // Same project and same named volume every time, so data is kept.
                bat 'docker compose up -d --no-build portal'
            }
        }

        stage('Health Check') {
            steps {
                bat 'docker compose up -d --no-build --wait --wait-timeout 60 portal'
                bat 'curl.exe --fail --silent --show-error --retry 3 http://localhost:5000/health'
                bat 'docker compose ps'
            }
        }
    }

    post {
        always {
            bat 'docker rm -f %DOCKER_TEST% %COMPOSE_TEST% 2>nul & exit /b 0'
            dir('.docker-ci') { deleteDir() }
            dir('results') { deleteDir() }
        }
    }
}
