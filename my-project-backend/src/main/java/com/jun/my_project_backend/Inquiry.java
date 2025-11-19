package com.jun.my_project_backend; // 패키지 주소 수정됨

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.CreationTimestamp;
import java.time.LocalDateTime;

@Entity
@Table(name = "inquiries")
@Getter
@NoArgsConstructor
public class Inquiry {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String name;

    @Column(nullable = false)
    private String email;

    private String company;

    private String phone;

    @Column(name = "service_category", nullable = false)
    private String serviceCategory;

    @Column(columnDefinition = "TEXT", nullable = false)
    private String message;

    @Column(name = "is_processed")
    private Boolean isProcessed = false;

    @CreationTimestamp
    @Column(name = "created_at", updatable = false)
    private LocalDateTime createdAt;

    public Inquiry(String name, String email, String company, String phone, String serviceCategory, String message) {
        this.name = name;
        this.email = email;
        this.company = company;
        this.phone = phone;
        this.serviceCategory = serviceCategory;
        this.message = message;
    }
}