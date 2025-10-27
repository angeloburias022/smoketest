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
    public ResponseEntity<String> updateUser(@PathVariable String id) {
        return ResponseEntity.ok("Updated user: " + id);
    }

    @DeleteMapping("/users/{id}")
    public ResponseEntity<Void> deleteUser(@PathVariable String id) {
        return ResponseEntity.noContent().build();
    }

    // Edge Case: 400 Bad Request
    @PostMapping("/users/validate")
    public ResponseEntity<String> validateUser(@RequestBody(required = true) String body) {
        if (body == null || body.trim().isEmpty()) {
            return ResponseEntity.badRequest().body("Validation failed: body is required");
        }
        return ResponseEntity.ok("Validation passed");
    }

    // Edge Case: 401 Unauthorized
    @GetMapping("/users/secure")
    public ResponseEntity<String> getSecureUsers(@RequestHeader(value = "Authorization", required = false) String auth) {
        if (auth == null || !auth.startsWith("Bearer ")) {
            return ResponseEntity.status(401).body("Unauthorized: Missing or invalid token");
        }
        return ResponseEntity.ok("Secure users data");
    }

    // Edge Case: 403 Forbidden
    @DeleteMapping("/users/admin/{id}")
    public ResponseEntity<String> deleteAdminUser(@RequestHeader(value = "Role", required = false) String role) {
        if (!"ADMIN".equals(role)) {
            return ResponseEntity.status(403).body("Forbidden: Admin role required");
        }
        return ResponseEntity.ok("Admin user deleted");
    }

    // Edge Case: 404 Not Found
    @GetMapping("/users/{id}")
    public ResponseEntity<String> getUserById(@PathVariable String id) {
        if ("999".equals(id)) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok("User found: " + id);
    }

    // Edge Case: 409 Conflict
    @PostMapping("/users/{username}")
    public ResponseEntity<String> createUserWithUsername(@PathVariable String username) {
        if ("existing-user".equals(username)) {
            return ResponseEntity.status(409).body("Conflict: Username already exists");
        }
        return ResponseEntity.status(201).body("User created: " + username);
    }

    // Edge Case: 422 Unprocessable Entity
    @PatchMapping("/users/{id}")
    public ResponseEntity<String> patchUser(@PathVariable String id, @RequestBody(required = false) String body) {
        if (body == null || body.trim().isEmpty()) {
            return ResponseEntity.status(422).body("Unprocessable Entity: Invalid data format");
        }
        return ResponseEntity.ok("User patched: " + id);
    }

    // Edge Case: 429 Too Many Requests (simulated)
    @GetMapping("/users/rate-limited")
    public ResponseEntity<String> getRateLimitedEndpoint(@RequestHeader(value = "X-Request-Count", required = false) String count) {
        try {
            int requestCount = count != null ? Integer.parseInt(count) : 0;
            if (requestCount > 10) {
                return ResponseEntity.status(429).body("Too Many Requests: Rate limit exceeded");
            }
        } catch (NumberFormatException e) {
            // Ignore invalid header
        }
        return ResponseEntity.ok("Rate limit OK");
    }

    // Edge Case: 500 Internal Server Error
    @GetMapping("/users/error")
    public ResponseEntity<String> getErrorEndpoint() {
        return ResponseEntity.status(500).body("Internal Server Error: Something went wrong");
    }

    // Edge Case: 503 Service Unavailable
    @GetMapping("/users/maintenance")
    public ResponseEntity<String> getMaintenanceEndpoint() {
        return ResponseEntity.status(503).body("Service Unavailable: Under maintenance");
    }

    // Edge Case: Redirect 301
    @GetMapping("/users/old")
    public ResponseEntity<Void> redirectOldEndpoint() {
        return ResponseEntity.status(301)
                .header("Location", "/api/users")
                .build();
    }

    // Edge Case: 204 No Content (different from DELETE)
    @PostMapping("/users/ping")
    public ResponseEntity<Void> pingEndpoint() {
        return ResponseEntity.noContent().build();
    }
}