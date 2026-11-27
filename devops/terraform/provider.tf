# Provider Configuration for Local Docker Infrastructure
# Connects to Docker daemon via local Unix socket on Linux/WSL2
# or named pipe on Windows.
provider "docker" {
  host = var.docker_host
}
