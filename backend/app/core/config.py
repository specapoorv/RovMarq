import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # System Node Settings
    NODE_NAME_COMMAND: str = "system_command_node"
    NODE_NAME_TELEMETRY: str = "system_telemetry_node"
    
    # InfluxDB Settings
    INFLUXDB_URL: str = os.getenv("INFLUXDB_URL", "http://localhost:8086")
    INFLUXDB_TOKEN: str = os.getenv("INFLUXDB_TOKEN", "my-super-secret-token")
    INFLUXDB_ORG: str = os.getenv("INFLUXDB_ORG", "system_org")
    INFLUXDB_BUCKET: str = os.getenv("INFLUXDB_BUCKET", "telemetry")

    # IP addresses (Reference Implementation: Rover)
    IP_BASE_STATION: str = "10.42.0.100"
    IP_REMOTE_SYSTEM: str = "10.42.0.99"
    IP_COMPUTE_NODE: str = "10.42.0.67"

    # Agent & SLM Settings
    VLLM_BASE_URL: str = os.getenv("VLLM_BASE_URL", "http://localhost:8000/v1")
    VLLM_API_KEY: str = os.getenv("VLLM_API_KEY", "EMPTY")
    AGENT_MODEL_NAME: str = "meta-llama/Llama-2-7b-chat-hf"

    class Config:
        env_file = ".env"

settings = Settings()
