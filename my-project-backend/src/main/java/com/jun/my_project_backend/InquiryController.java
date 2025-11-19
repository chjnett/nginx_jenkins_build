package com.jun.my_project_backend;

import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.mail.SimpleMailMessage;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/cms")
@RequiredArgsConstructor
public class InquiryController {

    private final InquiryRepository inquiryRepository;
    private final JavaMailSender mailSender;

    @PostMapping("/contact")
    public ResponseEntity<String> submitContact(@RequestBody InquiryRequestDto request) {


        Inquiry inquiry = new Inquiry(
                request.getName(),
                request.getEmail(),
                request.getCompany(),
                request.getPhone(),
                request.getService(),
                request.getMessage()
        );
        inquiryRepository.save(inquiry);

        // 2. 이메일 발송 (추가된 코드)
        sendEmailNotification(inquiry);

        return ResponseEntity.ok("문의 접수 완료!");
    }

    // 이메일 보내는 함수
    private void sendEmailNotification(Inquiry inquiry) {
        SimpleMailMessage message = new SimpleMailMessage();
        message.setTo("cheonhyeonjun583@gmail.com"); // 받는 사람 (작성자님 이메일)
        message.setSubject("[새로운 문의] " + inquiry.getName() + "님으로부터 문의가 왔습니다."); // 제목
        message.setText(
                "이름: " + inquiry.getName() + "\n" +
                        "이메일: " + inquiry.getEmail() + "\n" +
                        "연락처: " + inquiry.getPhone() + "\n" +
                        "회사: " + inquiry.getCompany() + "\n" +
                        "서비스: " + inquiry.getServiceCategory() + "\n" +
                        "--------------------------------\n" +
                        "내용:\n" + inquiry.getMessage()
        ); // 내용

        mailSender.send(message); // 전송!
    }
}