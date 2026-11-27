# ==============================================================================
# Terraform Main Configuration: Local Docker Infrastructure
# Provisions Docker Network, Persistent State Volume, Backend & Frontend Containers
# ==============================================================================

# 1. Dedicated Docker Network for secure internal container communication
resource "docker_network" "app_network" {
  name   = var.network_name
  driver = "bridge"
}

# 2. Persistent Docker Volume for ChromaDB vector store and SQLite memory
# Ensures persistent data is preserved across container rebuilds or updates
resource "docker_volume" "state_volume" {
  name = var.volume_name
  lifecycle {
    prevent_destroy = false
  }
}

# 3. Docker Image for Backend
resource "docker_image" "backend" {
  name = var.backend_image_name
  build {
    context    = "../.."
    dockerfile = "Dockerfile.backend"
  }
  keep_locally = true
}

# 4. Docker Image for Frontend
resource "docker_image" "frontend" {
  name = var.frontend_image_name
  build {
    context    = "../../frontend"
    dockerfile = "Dockerfile"
  }
  keep_locally = true
}

# 5. FastAPI Backend Container
resource "docker_container" "backend" {
  name  = "rag-agent-backend"
  image = docker_image.backend.image_id

  networks_advanced {
    name = docker_network.app_network.name
  }

  volumes {
    volume_name    = docker_volume.state_volume.name
    container_path = "/app/state"
  }

  ports {
    internal = 8000
    external = var.backend_port
  }

  env = [
    "GOOGLE_API_KEY=${var.google_api_key}",
    "CHROMA_DIR=/app/state/chroma_db",
    "SQLITE_PATH=/app/state/memory.sqlite",
    "MODEL_FAST=${var.model_fast}",
    "MODEL_HEAVY=${var.model_heavy}",
    "EMBEDDING_MODEL=${var.embedding_model}",
    "WEB_BACKEND=${var.web_backend}",
    "RETRIEVER_K=4",
    "LANGSMITH_TRACING=false"
  ]

  restart = "unless-stopped"
}

# 6. React 19 + Nginx Frontend Container
resource "docker_container" "frontend" {
  name  = "rag-agent-frontend"
  image = docker_image.frontend.image_id

  networks_advanced {
    name = docker_network.app_network.name
  }

  ports {
    internal = 80
    external = var.frontend_port
  }

  depends_on = [
    docker_container.backend
  ]

  restart = "unless-stopped"
}
