# Java 17 (Spring Boot 3.x)을 실행할 수 있는 깔끔한(slim) 환경을 가져옵니다
FROM openjdk:17-slim

# (중요) IntelliJ/Gradle로 빌드하면 .jar 파일은 'build/libs/' 폴더 안에 생성됩니다
# 이 파일을 'app.jar'라는 이름으로 Docker 이미지 안에 복사합니다
COPY build/libs/*.jar app.jar

# 이 Docker 이미지가 실행될 때 "java -jar /app.jar" 명령어를 자동으로 실행합니다
ENTRYPOINT ["java","-jar","/app.jar"]