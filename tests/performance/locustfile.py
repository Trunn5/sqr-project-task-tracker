"""Load tests for Task Tracker API using Locust."""

from locust import HttpUser, constant_throughput, task


class TaskTrackerUser(HttpUser):
    """Simulated user for load testing the Task Tracker API."""

    wait_time = constant_throughput(5)

    @task(3)
    def list_tasks(self) -> None:
        """List all tasks (weight 3 - most frequent)."""
        self.client.get("/tasks/")

    @task(2)
    def get_task(self) -> None:
        """Get a specific task by ID (weight 2)."""
        with self.client.get(
            "/tasks/1", name="/tasks/{task_id}", catch_response=True
        ) as response:
            if response.status_code == 404:
                response.success()

    @task(1)
    def create_task(self) -> None:
        """Create a new task (weight 1)."""
        self.client.post(
            "/tasks/",
            json={
                "title": "Load test task",
                "description": "Task created during load testing",
                "status": "pending",
                "priority": "medium",
            },
        )

    @task(1)
    def update_task(self) -> None:
        """Update a task (weight 1)."""
        with self.client.put(
            "/tasks/1",
            json={
                "title": "Updated load test task",
                "status": "in_progress",
            },
            name="/tasks/{task_id}",
            catch_response=True,
        ) as response:
            if response.status_code == 404:
                response.success()

    @task(1)
    def delete_task(self) -> None:
        """Delete a task (weight 1)."""
        with self.client.delete(
            "/tasks/1", name="/tasks/{task_id}", catch_response=True
        ) as response:
            if response.status_code == 404:
                response.success()
