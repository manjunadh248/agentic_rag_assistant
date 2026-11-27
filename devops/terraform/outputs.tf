output "frontend_url" {
  description = "Web URL to access the React 19 Frontend workspace"
  value       = "http://localhost:${var.frontend_port}"
}

output "backend_api_url" {
  description = "Base URL of the FastAPI Backend"
  value       = "http://localhost:${var.backend_port}"
}

output "backend_health_url" {
  description = "HTTP Health check endpoint for Nagios and monitoring"
  value       = "http://localhost:${var.backend_port}/api/health"
}

output "docker_network_name" {
  description = "Name of the provisioned Docker Network"
  value       = docker_network.app_network.name
}

output "docker_volume_name" {
  description = "Name of the persistent state volume"
  value       = docker_volume.state_volume.name
}

output "backend_container_id" {
  description = "Docker container ID of the FastAPI backend"
  value       = docker_container.backend.id
}

output "frontend_container_id" {
  description = "Docker container ID of the React frontend"
  value       = docker_container.frontend.id
}
