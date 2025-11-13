import uvicorn
from biblioteca.utils.config import get_config

if __name__ == "__main__":
    config = get_config()
    api_config = config.get("api", {})
    
    uvicorn.run(
        "biblioteca.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )

