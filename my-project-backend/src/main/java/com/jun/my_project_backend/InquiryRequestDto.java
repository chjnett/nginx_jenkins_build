package com.jun.my_project_backend;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import lombok.Getter;
import lombok.Setter;

@Getter @Setter
public class InquiryRequestDto {
    @NotBlank private String name;
    @NotBlank @Email private String email;
    private String company;
    private String phone;
    @NotBlank private String service;
    @NotBlank private String message;
}