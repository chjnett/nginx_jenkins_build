pipeline {
    agent any

    stages {
        stage('Checkout Code') {
            steps {
                // (필수) 이 주소는 본인의 GitHub 리포지토리 주소로 변경해야 합니다
                git 'https://github.com/your-username/WEB_OPS_CHAT.git' 
            }
        }

        stage('Build & Deploy Frontend') {
            steps {
                dir('frontend') { // 'frontend' 폴더로 이동 (이 경로는 맞음)
                    sh 'npm install'
                    sh 'npm run build'
                    // Nginx 설정 파일(/var/www/html/react-build)과 동일한 경로에 복사
                    sh 'rsync -avz --delete ./build/ /var/www/html/react-build/'
                }
            }
        }

        stage('Build Spring Backend') {
            steps {
                // (경로 수정!) 'my-project-backend' 폴더로 이동
                dir('my-project-backend') {
                    // (중요) Dockerfile이 .jar를 사용하므로, Jenkins가 먼저 .jar 파일을 생성해야 함
                    sh 'chmod +x ./gradlew'
                    sh './gradlew build'
                }
            }
        }

        stage('Build & Deploy Docker Backends') {
            steps {
                // docker-compose.yml을 사용하여 백엔드 이미지들을 새로 빌드
                sh 'docker-compose build backend-spring backend-python'
                
                // 앱 컨테이너만 교체 (DB는 건드리지 않음)
                sh 'docker-compose up -d --no-deps backend-spring backend-python'
            }
        }

        stage('Cleanup') {
            steps {
                // 불필요하게 쌓인 옛날 Docker 이미지 삭제
                sh 'docker image prune -f'
            }
        }
    }
}