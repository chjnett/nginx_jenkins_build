package com.jun.my_project_backend;

import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Getter
@Setter
@NoArgsConstructor
public class InquiryRequestDto {
    // 리액트 formData의 이름(name)과 똑같아야 합니다!
    private String name;
    private String email;
    private String company;
    private String phone;
    private String service; // 리액트가 보내는 이름
    private String message;
}