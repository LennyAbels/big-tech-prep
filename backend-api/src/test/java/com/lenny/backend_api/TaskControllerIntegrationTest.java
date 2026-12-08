package com.lenny.backend_api;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import static org.hamcrest.Matchers.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
class TaskControllerIntegrationTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private TaskRepository taskRepository;

    @BeforeEach
    void setUp() {
        // Limpiamos la BD H2 antes de cada test para que sean independientes y deterministas
        taskRepository.deleteAll();
    }

    @Test
    void createTask_WithValidPayload_ShouldReturn201Created() throws Exception {
        String validJson = """
                {
                    "title": "Aprender MockMvc en Spring Boot",
                    "completed": false
                }
                """;

        mockMvc.perform(post("/api/tasks")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(validJson))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.id").isNumber())
                .andExpect(jsonPath("$.title").value("Aprender MockMvc en Spring Boot"))
                .andExpect(jsonPath("$.completed").value(false));
    }

    @Test
    void createTask_WithBlankTitle_ShouldReturn400BadRequest() throws Exception {
        String invalidJson = """
                {
                    "title": "   ",
                    "completed": false
                }
                """;

        mockMvc.perform(post("/api/tasks")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(invalidJson))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.status").value(400));
    }

    @Test
    void getAllTasks_WithPaginationSortingAndTitleFilter_ShouldReturn200Ok() throws Exception {
        taskRepository.save(new Task("Estudiar AWS S3", false));
        taskRepository.save(new Task("Estudiar AWS IAM", true));
        taskRepository.save(new Task("Estudiar AWS EC2", false));
        taskRepository.save(new Task("Resolver LeetCode 100", true));

        // Filtramos por "aws" (3 coincidencias), ordenamos por title descendente (S3, IAM, EC2)
        // y pedimos la página 0 con tamaño 2 -> debe traer ["Estudiar AWS S3", "Estudiar AWS IAM"]
        mockMvc.perform(get("/api/tasks")
                        .param("title", "aws")
                        .param("page", "0")
                        .param("size", "2")
                        .param("sort", "title,desc"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.totalElements").value(3))
                .andExpect(jsonPath("$.totalPages").value(2))
                .andExpect(jsonPath("$.content", hasSize(2)))
                .andExpect(jsonPath("$.content[0].title").value("Estudiar AWS S3"))
                .andExpect(jsonPath("$.content[1].title").value("Estudiar AWS IAM"));
    }

    @Test
    void getTaskById_WhenNotFound_ShouldReturn404NotFound() throws Exception {
        mockMvc.perform(get("/api/tasks/99999"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.status").value(404));
    }
}
