package com.jun.my_project_backend;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class InquiryService {
    private final InquiryRepository inquiryRepository;
    public InquiryService(InquiryRepository inquiryRepository) {
        this.inquiryRepository = inquiryRepository;
    }
    @Transactional
    public void createInquiry(InquiryRequestDto requestDto) {
        Inquiry inquiry = new Inquiry();
        inquiry.setName(requestDto.getName());
        inquiry.setEmail(requestDto.getEmail());
        inquiry.setCompany(requestDto.getCompany());
        inquiry.setPhone(requestDto.getPhone());
        inquiry.setService(requestDto.getService());
        inquiry.setMessage(requestDto.getMessage());
        inquiryRepository.save(inquiry);
    }
}