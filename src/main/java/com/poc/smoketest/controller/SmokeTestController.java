package com.poc.smoketest.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
public class SmokeTestController {

    @GetMapping("/users")
    public ResponseEntity<String> getUsers() {
        return ResponseEntity.ok("Users OK");
    }

    @PostMapping("/users")
    public ResponseEntity<String> createUser() {
        return ResponseEntity.status(201).body("Created");
    }

    @PutMapping("/users/{id}")
    public ResponseEntity<String> updateUser() {
        return ResponseEntity.ok("Updated");
    }

    @DeleteMapping("/users/{id}")
    public ResponseEntity<Void> deleteUser() {
        return ResponseEntity.noContent().build();
    }
}
