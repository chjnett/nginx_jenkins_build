package com.jun.my_project_backend;

import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Getter
@Setter
@NoArgsConstructor
public class InquiryRequestDto {

    private String name;
    private String email;
    private String company;
    private String phone;
    private String service; // 리액트가 보내는 이름
    private String message;
}