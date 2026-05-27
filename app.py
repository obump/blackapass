from blackpass.config import Settings
from blackpass.server import create_app


settings = Settings.from_env()
app = create_app(settings)


if __name__ == "__main__":
    app.run(
        host=settings.app_host,
        port=settings.app_port,
        debug=settings.app_debug,
        threaded=True,
    )

