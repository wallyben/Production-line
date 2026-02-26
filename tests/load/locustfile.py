from locust import HttpUser, between, task


class RevenueUser(HttpUser):
    wait_time = between(0.1, 0.5)
    headers = {"X-API-Key": "CHANGE_ME"}

    @task(3)
    def get_total(self):
        self.client.get("/api/v1/revenue/total", headers=self.headers)

    @task(2)
    def get_entries(self):
        self.client.get("/api/v1/revenue/entries?limit=20", headers=self.headers)

    @task(1)
    def health_check(self):
        self.client.get("/api/v1/health")
