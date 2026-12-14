pipeline {
    agent any

    parameters {
        choice(
            name: 'TARGET_SUITE',
            choices: [
                'all',
                'smoke',
                'master_management/rac_clinic_masters/icu_module/tests',
                'master_management/rac_clinic_masters/biochemical_and_imaging_module/tests',
                'master_management/rac_clinic_masters/procedure_cert_diet_module/tests',
                'master_management/rac_clinic_masters/ayurvedic_case-closure_ques_module/tests',
                'master_management/rac_clinic_masters/baseline_module/tests',
                'master_management/rac_clinic_masters/visit_module/tests',
                'master_management/rac_clinic_masters/onexam_module/tests',
                'master_management/dwc_clinic_masters/baseline_module/tests',
                'master_management/dwc_clinic_masters/visit_module/tests',
                'master_management/dwc_clinic_masters/onexam_module/tests',
                'master_management/dwc_clinic_masters/allother_remaining_module/tests',
                'transaction_management/baseline_module/tests',
                'transaction_management/onexam_module/tests',
                'transaction_management/visit_module/tests',
                'master_management',
                'transaction_management'
            ],
            description: 'Test suite or module directory to run (select smoke for non-destructive read-only smoke gate)'
        )
        string(
            name: 'PYTEST_MARKER',
            defaultValue: '',
            description: 'Optional pytest marker filter (e.g. smoke, ayu_cc_ques, proc_cert_diet, bio_img, icu, rac, dwc, baseline, visit, onexam, positive, negative)'
        )
        choice(
            name: 'BROWSER',
            choices: ['chromium'],
            description: 'Supported Playwright browser engine'
        )
        booleanParam(
            name: 'RUN_LIVE_E2E',
            defaultValue: true,
            description: 'Run live Playwright headless browser tests (false = syntax, unit & Excel collection gate only)'
        )
        booleanParam(
            name: 'DISABLE_AUTH_CACHE',
            defaultValue: false,
            description: 'Force fresh SSO authentication per run instead of reusing .auth/session_storage_state.json'
        )
        booleanParam(
            name: 'IGNORE_HTTPS_ERRORS',
            defaultValue: false,
            description: 'Allow TLS certificate exceptions only if target staging environment uses self-signed certificates'
        )
        booleanParam(
            name: 'CHROMIUM_NO_SANDBOX',
            defaultValue: false,
            description: 'Explicitly pass --no-sandbox only if container runtime restricts Chromium sandboxing'
        )
    }

    environment {
        CI = 'true'
        HEADLESS = 'true'
        DEFAULT_CLINIC = 'RAC'
        BROWSER_TIMEOUT = '30000'
        VIEWPORT_WIDTH = '1920'
        VIEWPORT_HEIGHT = '1080'
        AUTO_OPEN_REPORT = 'false'
        PYTHONUNBUFFERED = '1'
        // Configure BASE_URL, MAIN_APP_URL, and 'rasayu-admin-creds' in Jenkins Credentials / Global Env
        BASE_URL = "${env.BASE_URL ?: 'http://54.169.232.62/admin/'}"
        MAIN_APP_URL = "${env.MAIN_APP_URL ?: 'https://rasayu-stg.corecotechnologies.com/'}"
    }

    options {
        timestamps()
        timeout(time: 60, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20', artifactNumToKeepStr: '10'))
    }

    stages {
        stage('Setup Python & Playwright Environment') {
            steps {
                script {
                    def selectedBrowser = params.BROWSER ?: 'chromium'
                    withEnv(["TARGET_BROWSER=${selectedBrowser}"]) {
                        if (isUnix()) {
                            sh '''
                                [ -d .venv ] || python3 -m venv .venv
                                . .venv/bin/activate
                                python -m pip install --upgrade pip
                                pip install -r requirements.txt
                                python -m playwright install "${TARGET_BROWSER}"
                            '''
                        } else {
                            bat '''
                                if not exist .venv python -m venv .venv
                                call .venv\\Scripts\\activate.bat
                                python -m pip install --upgrade pip
                                pip install -r requirements.txt
                                python -m playwright install "%TARGET_BROWSER%"
                            '''
                        }
                    }
                }
            }
        }

        stage('Static Syntax, Unit Checks & Excel Discovery Gate') {
            steps {
                script {
                    withCredentials([usernamePassword(credentialsId: 'rasayu-admin-creds', usernameVariable: 'ADMIN_USERNAME', passwordVariable: 'ADMIN_PASSWORD')]) {
                        if (isUnix()) {
                            sh '''
                                . .venv/bin/activate
                                mkdir -p reports
                                python -m compileall -q shared_tools master_management transaction_management conftest.py
                                python -m pytest shared_tools/tests -v --strict-markers -o addopts=""
                                python -m pytest --collect-only -q --strict-markers -o addopts=""
                            '''
                        } else {
                            bat '''
                                call .venv\\Scripts\\activate.bat
                                if not exist reports mkdir reports
                                python -m compileall -q shared_tools master_management transaction_management conftest.py
                                python -m pytest shared_tools/tests -v --strict-markers -o addopts=""
                                python -m pytest --collect-only -q --strict-markers -o addopts=""
                            '''
                        }
                    }
                }
            }
        }

        stage('Execute Automated Playwright Suite') {
            when {
                expression { return params.RUN_LIVE_E2E == true }
            }
            steps {
                script {
                    def isSmoke = (params.TARGET_SUITE == 'smoke')
                    def targetArg = (params.TARGET_SUITE == 'all' || isSmoke) ? 'transaction_management master_management' : params.TARGET_SUITE
                    def rawMarker = params.PYTEST_MARKER?.trim()
                    if (isSmoke && !rawMarker) {
                        rawMarker = 'smoke and read'
                    }
                    def markerArg = rawMarker ? "-m \"${rawMarker}\"" : ''
                    def browserArg = "--browser ${params.BROWSER ?: 'chromium'}"
                    def authCacheEnv = params.DISABLE_AUTH_CACHE ? '1' : '0'
                    def tlsEnv = params.IGNORE_HTTPS_ERRORS ? 'true' : 'false'
                    def sandboxEnv = params.CHROMIUM_NO_SANDBOX ? 'true' : 'false'

                    withCredentials([usernamePassword(credentialsId: 'rasayu-admin-creds', usernameVariable: 'ADMIN_USERNAME', passwordVariable: 'ADMIN_PASSWORD')]) {
                        withEnv([
                            "DISABLE_AUTH_CACHE=${authCacheEnv}",
                            "IGNORE_HTTPS_ERRORS=${tlsEnv}",
                            "CHROMIUM_NO_SANDBOX=${sandboxEnv}",
                            "BROWSER=${params.BROWSER ?: 'chromium'}"
                        ]) {
                            if (isUnix()) {
                                sh """
                                    . .venv/bin/activate
                                    python -m pytest ${targetArg} ${markerArg} --headless ${browserArg}
                                """
                            } else {
                                bat """
                                    call .venv\\Scripts\\activate.bat
                                    python -m pytest ${targetArg} ${markerArg} --headless ${browserArg}
                                """
                            }
                        }
                    }
                }
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/junit.xml'
            archiveArtifacts artifacts: 'reports/**, **/screenshots/**', allowEmptyArchive: true, fingerprint: true
        }
    }
}
