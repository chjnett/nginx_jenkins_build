package com.jun.my_project_backend;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/cms") // Nginx 프록시 경로
public class InquiryController {
    private final InquiryService inquiryService;
    public InquiryController(InquiryService inquiryService) {
        this.inquiryService = inquiryService;
    }

    // React가 호출할 최종 경로: POST /api/cms/contact
    @PostMapping("/contact")
    public ResponseEntity<String> submitInquiry(
            @Valid @RequestBody InquiryRequestDto requestDto
    ) {
        inquiryService.createInquiry(requestDto);
        return ResponseEntity.ok("문의가 성공적으로 접수되었습니다.");
    }
}