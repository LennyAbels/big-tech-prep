package com.lenny.backend_api;

import jakarta.validation.Valid;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.web.PageableDefault;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.Set;

@RestController
@RequestMapping("/api/tasks")
public class TaskController {

    private static final Set<String> ALLOWED_SORT_FIELDS = Set.of("id", "title", "completed");

    private final TaskRepository taskRepository;

    public TaskController(TaskRepository taskRepository) {
        this.taskRepository = taskRepository;
    }

    // 1. CREATE (POST /api/tasks)
    @PostMapping
    public ResponseEntity<Task> create(@Valid @RequestBody Task request) {
        Task newTask = new Task(request.getTitle(), request.isCompleted());
        Task savedTask = taskRepository.save(newTask);
        return ResponseEntity.status(HttpStatus.CREATED).body(savedTask);
    }

    // 2. READ ALL PAGINATED, SORTED & FILTERED (GET /api/tasks?title=aws&page=0&size=5&sort=title,asc)
    @GetMapping
    public Page<Task> getAll(
            @RequestParam(required = false) String title,
            @PageableDefault(page = 0, size = 10, sort = "id", direction = Sort.Direction.ASC) Pageable pageable
    ) {
        for (Sort.Order order : pageable.getSort()) {
            if (!ALLOWED_SORT_FIELDS.contains(order.getProperty())) {
                throw new ResponseStatusException(
                        HttpStatus.BAD_REQUEST,
                        "Invalid sort field: '" + order.getProperty() + "'. Allowed fields: " + ALLOWED_SORT_FIELDS
                );
            }
        }

        if (title != null && !title.isBlank()) {
            return taskRepository.findByTitleContainingIgnoreCase(title.trim(), pageable);
        }

        return taskRepository.findAll(pageable);
    }

    // 2.1 READ ONE (GET /api/tasks/{id})
    @GetMapping("/{id}")
    public Task getById(@PathVariable Long id) {
        return taskRepository.findById(id)
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND, "Task not found with id: " + id
                ));
    }

    // 3. UPDATE (PUT /api/tasks/{id})
    @PutMapping("/{id}")
    public Task update(@PathVariable Long id, @Valid @RequestBody Task request) {
        return taskRepository.findById(id)
                .map(existingTask -> {
                    existingTask.setTitle(request.getTitle());
                    existingTask.setCompleted(request.isCompleted());
                    return taskRepository.save(existingTask);
                })
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND, "Task not found with id: " + id
                ));
    }

    // 4. DELETE (DELETE /api/tasks/{id})
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable Long id) {
        if (!taskRepository.existsById(id)) {
            throw new ResponseStatusException(
                    HttpStatus.NOT_FOUND, "Task not found with id: " + id
            );
        }
        taskRepository.deleteById(id);
        return ResponseEntity.noContent().build();
    }
}