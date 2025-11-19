package com.jun.my_project_backend; // 패키지 주소 수정됨

import org.springframework.data.jpa.repository.JpaRepository;

public interface InquiryRepository extends JpaRepository<Inquiry, Long> {
}