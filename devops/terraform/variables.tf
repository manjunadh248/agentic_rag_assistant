variable "docker_host" {
  description = "Docker daemon socket URI (unix:///var/run/docker.sock for Linux/WSL2)"
  type        = string
  default     = "unix:///var/run/docker.sock"
}

variable "network_name" {
  description = "Name of the Docker bridge network connecting frontend and backend"
  type        = string
  default     = "rag-assistant-network"
}

variable "volume_name" {
  description = "Name of the persistent Docker volume for ChromaDB and SQLite state"
  type        = string
  default     = "rag-assistant-state"
}

variable "backend_image_name" {
  description = "Docker image tag for the FastAPI backend"
  type        = string
  default     = "rag-agent-backend:latest"
}

variable "frontend_image_name" {
  description = "Docker image tag for the React/Nginx frontend"
  type        = string
  default     = "rag-agent-frontend:latest"
}

variable "backend_port" {
  description = "Host port mapped to the FastAPI backend container"
  type        = number
  default     = 8000
}

variable "frontend_port" {
  description = "Host port mapped to the React frontend Nginx container"
  type        = number
  default     = 8080
}

variable "google_api_key" {
  description = "Google Gemini API Key for LLM and Embeddings"
  type        = string
  default     = ""
  sensitive   = true
}

variable "model_fast" {
  description = "Fast model for routine extraction and evaluations"
  type        = string
  default     = "gemini-2.5-flash-lite"
}

variable "model_heavy" {
  description = "Heavy model for reasoning and synthesis"
  type        = string
  default     = "gemini-2.5-flash"
}

variable "embedding_model" {
  description = "Embedding model for Chroma vector store"
  type        = string
  default     = "gemini-embedding-001"
}

variable "web_backend" {
  description = "Web search backend (duckduckgo or tavily)"
  type        = string
  default     = "duckduckgo"
}
